# Both directions, 10 seeds. Question: do the two networks learn the straight line at the same time?
import torch, numpy as np, os; os.nice(19); torch.set_num_threads(2); torch.manual_seed(0); rng=np.random.default_rng(0)
F={"sin":np.sin,"exp":lambda x:np.exp(.5*x),"cube":lambda x:x**3,"tanh2x":lambda x:np.tanh(2*x),"2x":lambda x:2*x}; S=(.1,.316); K=10; n=1000
X=[];Y=[];tag=[]
for m,f in F.items():
    for s in S:
        for k in range(K):
            x=rng.normal(size=n); y=f(x)+s*rng.normal(size=n); z=lambda v:(v-v[:800].mean())/v[:800].std(); x,y=z(x),z(y)
            X+=[x,y]; Y+=[y,x]; tag+=[(m,s,k,0),(m,s,k,1)]
X=torch.tensor(np.array(X),dtype=torch.float32)[...,None]; Y=torch.tensor(np.array(Y),dtype=torch.float32)[...,None]; B=len(X); d=[1,64,64,1]
W=[];b=[]
for i in range(3):
    w=torch.randn(B//2,d[i],d[i+1])*(5/3 if i<2 else 1)*(2/(d[i]+d[i+1]))**.5; W.append(w.repeat_interleave(2,0).requires_grad_()); b.append(torch.zeros(B,1,d[i+1],requires_grad=True))
def net(x):
    for i in range(3):
        x=torch.baddbmm(b[i],x,W[i]); x=torch.tanh(x) if i<2 else x
    return x
opt=torch.optim.Adam(W+b,lr=1e-3); H=[];L=[];T=[]
import time; t0=time.time()
for t in range(2001):
    if t%5==0 and (t<=400 or t%25==0):
        with torch.no_grad():
            p=net(X[:,800:]); H.append(((p-Y[:,800:])**2).mean((1,2)).numpy()); T.append(t)
            q=net(X[:,:800]); xx=X[:,:800]; sl=(q*xx).mean(1)/(xx*xx).mean(1); L.append(sl[:,0].numpy())   # slope of the net's own best line
    j=torch.randint(0,800,(128,)); loss=((net(X[:,j])-Y[:,j])**2).mean((1,2)).sum(); opt.zero_grad(); loss.backward(); opt.step()
    if t==100: print("100 steps",round(time.time()-t0,1),flush=True)
rho=np.array([(X[i,:800,0]*Y[i,:800,0]).mean().item() for i in range(B)]); 
testline=np.array([((Y[i,800:,0]-rho[i]*X[i,800:,0])**2).mean().item() for i in range(B)])
np.savez("line.npz",H=np.array(H),L=np.array(L),T=T,rho=rho,testline=testline,tag=np.array([str(x) for x in tag])); print("done",time.time()-t0)

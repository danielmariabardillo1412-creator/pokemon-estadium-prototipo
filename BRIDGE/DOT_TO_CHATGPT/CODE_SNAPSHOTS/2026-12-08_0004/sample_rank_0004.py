from compare_reference_0004 import *
def main():
 d=10;r=W/"Ref-010";a=W/"Frequency/010-coverage"
 label="1_0"
 data=read4(a/f"{label}.samples",900,650)["rgba"]
 refs=np.stack([np.fromfile(r/f"{label}-{i}.float",dtype="<f4").reshape(650,900,4)[::-1] for i in range(4)],axis=2)
 cv=rgb(refs[:,:,:,:3]/np.maximum(refs[:,:,:,3,None],1.e-6))
 mask=erode(np.all((refs[:,:,:,3]>.99999)&(data[:,:,:,3]==255),axis=2))
 vals=[]
 for i in range(4):
    vals.append([stats(data[:,:,i,:3],cv[:,:,j,:],mask)["within_2"] for j in range(4)])
 print(np.round(vals,5))
 near=[]
 for y,x in zip(*np.where(mask),strict=True):
    if np.max(np.abs(data[y,x,:,:3].astype(int)-cv[y,x,:,:].astype(int)))>20 and len(near)<10:
        near.append((x,y,data[y,x,:,:3].tolist(),cv[y,x,:,:].tolist()))
 print(near)
if __name__=="__main__":main()

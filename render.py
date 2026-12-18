import sys, numpy as np, trimesh, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
d=sys.argv[1]; M={n:trimesh.load(f'{d}/{n}.stl') for n in ('base','lid','board','cells')}
COL={'base':(0.17,0.17,0.19),'lid':(0.85,0.48,0.10),'board':(0.2,0.55,0.25),'cells':(0.75,0.3,0.3)}
def draw(ax,parts,elev,azim,off={},alpha={}):
    L=np.array([0.4,-0.5,0.8]); L/=np.linalg.norm(L)
    allv=[]
    for n in parts:
        m=M[n].copy(); m.apply_translation(off.get(n,(0,0,0)))
        sh=np.clip(0.35+0.65*np.abs(m.face_normals@L),0,1)
        cols=np.c_[np.outer(sh,COL[n]),np.full(len(sh),alpha.get(n,1))]
        pc=Poly3DCollection(m.triangles,facecolors=cols,edgecolors='none'); ax.add_collection3d(pc); allv.append(m.vertices)
    v=np.vstack(allv); c=(v.max(0)+v.min(0))/2; r=(v.max(0)-v.min(0)).max()/2
    r*=0.62; ax.set_xlim(c[0]-r,c[0]+r); ax.set_ylim(c[1]-r,c[1]+r); ax.set_zlim(c[2]-r,c[2]+r); ax.set_box_aspect((1,1,1))
    ax.view_init(elev,azim); ax.set_axis_off()
fig=plt.figure(figsize=(16,12),dpi=100)
a=fig.add_subplot(2,2,1,projection='3d'); draw(a,['base','lid'],50,-125); a.set_title('Closed, from above the USB-C end: screen window, 2 keys, USB-C',fontsize=13)
a=fig.add_subplot(2,2,2,projection='3d'); draw(a,['base','lid'],-30,-120); a.set_title('Underside: feet + 4 x M2 counterbores',fontsize=13)
a=fig.add_subplot(2,2,3,projection='3d'); draw(a,['base','cells','board','lid'],22,-55,off={'lid':(0,0,45),'board':(0,0,22)}); a.set_title('Exploded: base + cells, T096, lid',fontsize=13)
# section through screen centre
a=fig.add_subplot(2,2,4)
for n in ('base','lid','board','cells'):
    seg=trimesh.intersections.mesh_plane(M[n],[1,0,0],[14,0,0])
    from matplotlib.collections import LineCollection
    a.add_collection(LineCollection(seg[:,:,1:],colors=[COL[n]],linewidths=1.6))
a.autoscale()
a.axhline(0,color='#36c',lw=0.8,ls='--'); a.text(-24,0.6,'Z=0: T096 underside = cell tangent plane',color='#36c',fontsize=9)
a.set_xlim(-28,28); a.set_ylim(-26,15); a.set_aspect('equal'); a.set_title('Section at X=14 (through a pair of snap arms and the screen)',fontsize=13); a.grid(alpha=0.3)
plt.tight_layout(); plt.savefig(f'{d}/views.png'); print('ok')

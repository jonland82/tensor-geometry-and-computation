"""Exact finite relay fronts and seeded travel times on a disordered grid."""
import heapq
import numpy as np
import matplotlib.pyplot as plt
from scipy.spatial import ConvexHull
from common import save, write_json

def reachable(steps,rounds):
    points={(0,0)}
    for _ in range(rounds):
        points={(x+dx,y+dy) for x,y in points for dx,dy in steps}
    return np.array(sorted(points),dtype=float)

def run():
    axis=[(0,0),(5,0),(-5,0),(0,5),(0,-5)]
    rich=axis+[(sx*a,sy*b) for a,b in ((3,4),(4,3)) for sx in (-1,1) for sy in (-1,1)]
    theta=np.linspace(0,2*np.pi,361)
    fig,axes=plt.subplots(1,2,figsize=(11,5))
    for ax,steps,title in zip(axes,(axis,rich),("Axis-only relays","Twelve relay directions")):
        points=reachable(steps,8)/8
        hull=ConvexHull(points); vertices=points[hull.vertices]
        boundary=np.vstack([vertices,vertices[0]])
        ax.scatter(points[:,0],points[:,1],s=2,alpha=.18,color="#2468a2")
        ax.plot(boundary[:,0],boundary[:,1],color="#2468a2",label="Convex hull of exact reachable set")
        ax.plot(5*np.cos(theta),5*np.sin(theta),"k--",label="Price-budget ceiling")
        ax.set(title=title,xlabel="x / rounds",ylabel="y / rounds",xlim=(-5.5,5.5),ylim=(-5.5,5.5))
        ax.set_aspect("equal")
        # Every finite path respects the price-derived Euclidean ceiling.
        assert np.max(np.linalg.norm(points,axis=1)) <= 5+1e-12
        assert np.isclose(hull.volume,ConvexHull(np.array(steps)).volume)
    axes[1].legend(loc="upper center",fontsize=8)
    save(fig,"07_reachable_fronts")
    # Radial boundary speed, not the support function/projected speed V(w).
    fig,ax=plt.subplots(figsize=(6,6),subplot_kw={"projection":"polar"})
    for steps,label in ((axis,"Axis-only"),(rich,"Twelve directions")):
        hull=ConvexHull(np.array(steps))
        normals=hull.equations[:,:2]; offsets=hull.equations[:,2]
        directions=np.column_stack([np.cos(theta),np.sin(theta)])
        dots=directions@normals.T
        limits=np.full_like(dots,np.inf)
        np.divide(-offsets[None,:],dots,out=limits,where=dots>1e-12)
        speeds=np.min(limits,axis=1)
        ax.plot(theta,speeds,label=label)
        if label == "Axis-only":
            assert np.allclose(speeds,5/(np.abs(np.cos(theta))+np.abs(np.sin(theta))))
    ax.plot(theta,np.full_like(theta,5),"k--",label="Budget ceiling")
    ax.set_title("Directional propagation speed\nRadius of the attainable velocity set",pad=24)
    ax.set_ylim(0,5.5); ax.legend(loc="lower center",bbox_to_anchor=(.5,-.2),fontsize=9,ncol=3)
    save(fig,"08_directional_speeds")
    size=151; center=size//2; rng=np.random.default_rng(20261213)
    horizontal=rng.uniform(1,3,(size,size-1))
    vertical=rng.uniform(1,3,(size-1,size))
    times=np.full((size,size),np.inf); times[center,center]=0
    queue=[(0.,center,center)]
    while queue:
        time,y,x=heapq.heappop(queue)
        if time != times[y,x]: continue
        candidates=[]
        if x+1<size: candidates.append((y,x+1,horizontal[y,x]))
        if x>0: candidates.append((y,x-1,horizontal[y,x-1]))
        if y+1<size: candidates.append((y+1,x,vertical[y,x]))
        if y>0: candidates.append((y-1,x,vertical[y-1,x]))
        for ny,nx,cost in candidates:
            arrival=time+cost
            if arrival < times[ny,nx]:
                times[ny,nx]=arrival; heapq.heappush(queue,(arrival,ny,nx))
    coords=np.arange(size)-center
    xx,yy=np.meshgrid(coords,coords)
    assert np.all(times >= np.sqrt(xx**2+yy**2)-1e-10)
    fig,axes=plt.subplots(1,2,figsize=(11,5))
    levels=[20,40,60]
    contours=axes[0].contour(xx,yy,times,levels=levels,cmap="viridis")
    axes[0].clabel(contours,inline=True,fmt="t = %d")
    axes[0].set(title="One seeded grid: exact earliest arrival fronts",xlabel="x",ylabel="y")
    axes[0].set_aspect("equal"); axes[0].set_xlim(-45,45); axes[0].set_ylim(-45,45)
    angles=np.linspace(0,2*np.pi,73)
    samples=[]
    for radius in (15,30,60):
        x=np.rint(radius*np.cos(angles)).astype(int)
        y=np.rint(radius*np.sin(angles)).astype(int)
        speeds=np.hypot(x,y)/times[y+center,x+center]
        axes[1].plot(angles*180/np.pi,speeds,label=f"Target radius {radius}")
        samples.append(dict(radius=radius,min_speed=float(speeds.min()),max_speed=float(speeds.max())))
    axes[1].set(title="Finite-distance angular variation remains",xlabel="Direction (degrees)",
                ylabel="Distance / earliest arrival time",ylim=(0,1))
    axes[1].legend(fontsize=9)
    save(fig,"09_disordered_grid")
    write_json("propagation",dict(seed=20261213,grid_size=size,edge_time_range=[1,3],
        axis_diagonal_speed=5/np.sqrt(2),budget_speed=5,finite_grid_samples=samples))
    print("Propagation: exact eight-round fronts and Dijkstra arrival times on 22,801 sites.")

if __name__ == "__main__": run()

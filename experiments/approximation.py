"""Separate tensor-norm sensitivity from an operational copying error."""
from fractions import Fraction
import math
import numpy as np
import matplotlib.pyplot as plt
from common import save, write_json

def required_bits(n, failure):
    needed = (1-failure) * (1 << n)
    successes = (needed.numerator + needed.denominator - 1)//needed.denominator
    return (max(1,successes)-1).bit_length()

def run():
    eps = np.geomspace(1e-8,1,400)
    distance = eps/np.sqrt(1+eps**2)
    fig,axes = plt.subplots(1,2,figsize=(11,4.5))
    axes[0].plot(eps,np.ones_like(eps),color="#2468a2",label="Exact price / L")
    axes[0].scatter([0],[0],color="#2468a2",zorder=4)
    axes[0].scatter([0],[1],facecolors="white",edgecolors="#2468a2",zorder=4)
    axes[0].set_xscale("symlog",linthresh=1e-8)
    axes[0].set(xlabel="Perturbation amplitude ε",ylabel="Exact price / L",ylim=(-.05,1.15),
                title="Exact price jumps at ε = 0")
    axes[1].loglog(eps,distance,color="#d47725")
    axes[1].set(xlabel="Perturbation amplitude ε",ylabel="Distance to nearest product tensor",
                title="Normalized tensor approaches a product smoothly")
    save(fig,"05_exact_price_instability")
    failures = [Fraction(i,1000) for i in range(1001)]
    fig,ax = plt.subplots(figsize=(7.5,4.8))
    table=[]
    for n in (4,8,16):
        costs=[required_bits(n,e) for e in failures]
        ax.step([float(e) for e in failures],costs,where="post",label=f"{n}-bit input")
        for e,b in zip(failures,costs):
            assert Fraction(1 << b,1 << n) >= 1-e
            if b: assert Fraction(1 << (b-1),1 << n) < 1-e
        for e in (Fraction(0),Fraction(1,10),Fraction(1,2),Fraction(9,10),Fraction(99,100)):
            table.append(dict(n=n,failure=str(e),bits=required_bits(n,e)))
    ax.set(xlabel="Allowed probability of an incorrect entire string",
           ylabel="Minimum fixed-length transmitted bits",
           title="Uniform-input copying: small error saves no whole bit",xlim=(0,1))
    ax.legend(); save(fig,"06_copy_error_tradeoff")
    # Exhaust all encoders and decoders for n=2, b=1, as a small independent check.
    from itertools import product
    best=0
    for encoder in product(range(2),repeat=4):
        for decoder in product(range(4),repeat=2):
            best=max(best,sum(decoder[encoder[x]] == x for x in range(4)))
    assert best == 2
    write_json("approximation",dict(copy_tradeoff=table,
        exhaustive_n2_b1_max_correct=best,epsilon_min=float(eps[0]),
        distance_at_epsilon_min=float(distance[0])))
    print("Approximation: 3,003 exact rational tradeoff checks; n=2 encoder/decoder census passed.")

if __name__ == "__main__": run()

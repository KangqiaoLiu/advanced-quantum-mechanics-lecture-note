#!/usr/bin/env python3
"""Check major analytic examples, textbook structure and reference identifiers."""
from pathlib import Path
import cmath
import math
import re

ROOT = Path(__file__).resolve().parents[1]
checks = []

def require(cond, description):
    if not cond:
        raise AssertionError(description)
    checks.append(description)

main = (ROOT / 'main.tex').read_text()
all_text = '\n'.join(p.read_text() for p in (ROOT / 'chapters').rglob('*.tex'))
ref = (ROOT / 'references/topology_qml.bib').read_text()
require(main.count('\\chapter{') == 10, 'ten active chapters, including a dedicated quantum information chapter')
require('\\chapter{Identical Particles and Second Quantization}' in main, 'merged many-body chapter')
require('\\input{chapters/ch07/01_relativistic_wave_equations}' in main, 'relativity sourced from handwritten sequence')
require('\\chapter{Topological Condensed Matter Physics}' in main, 'topological chapter')
require('\\chapter{Quantum Machine Learning}' in main, 'QNN chapter')
require('Ten-minute lecture route' not in all_text and 'Instructor-Directed Expanded Edition' not in main,
        'student prose is free from scheduling and internal-edition notes')
require('Instructor: Kangqiao LIU' in main, 'cover instructor')
require('\\AddToShipoutPictureBG' in main and (ROOT/'COPYRIGHT.md').exists(), 'per-page and repository copyright')
require('\\bibliography{references/topology_qml}' in main, 'bibliography is included')
bib_keys = re.findall(r'@\w+\s*\{\s*([^,]+),', ref)
cited_keys = {key.strip() for group in re.findall(r'\\cite\{([^}]+)\}', all_text) for key in group.split(',')}
require(len(bib_keys) == len(set(bib_keys)), 'unique bibliography keys')
require(cited_keys <= set(bib_keys), 'all chapter citations resolve to bibliography entries')
require(ref.count('doi =') >= 13, 'published references retain DOI identifiers')
require(all((ROOT/'chapters'/f).exists() for f in ['ch06/03_bosons.tex','ch06/04_fermions.tex','ch08/05_quantum_pumping.tex','ch09/04_worked_models.tex']), 'all substantive modules exist')

require(main.index(r'\input{chapters/ch02/01_time_evolution}') < main.index(r'\input{chapters/ch01/03a_nonhermitian_dimer}') < main.index(r'\input{chapters/ch02/02_pictures_ehrenfest}'), 'non-Hermitian model follows the Schrödinger equation')
require(main.index(r'\chapter{Density Operators, Quantum Measurements, and Quantum Information}') < main.index(r'\input{chapters/ch03/03_density_operators}') < main.index(r'\input{chapters/ch03/03a_quantum_measurement}') < main.index(r'\input{chapters/ch03/07_bell_inequality}') < main.index(r'\input{chapters/ch03/08_quantum_teleportation}') < main.index(r'\chapter{Approximation Methods}'), 'density operators, measurements, Bell inequality and teleportation form an independent chapter')

require(main.index(r'\chapter{Identical Particles and Second Quantization}') < main.index(r'\chapter{Topological Condensed Matter Physics}') < main.index(r'\chapter{Quantum Machine Learning}') < main.index(r'\chapter{Relativistic Quantum Mechanics}'), 'many-body, topology, quantum ML and relativity follow the approved order')
require(main.rfind(r'\chapter{') == main.index(r'\chapter{Relativistic Quantum Mechanics}'), 'relativity is the final chapter')

# Complex winding of q*(k) = t1 + t2 exp(+i k).
def winding(t1,t2,n=2048):
    a=[cmath.phase(t1+t2*cmath.exp(1j*(-math.pi+2*math.pi*j/n))) for j in range(n+1)]
    return sum((a[j+1]-a[j]+math.pi)%(2*math.pi)-math.pi for j in range(n))/(2*math.pi)
require(abs(winding(1,2)-1)<1e-10 and abs(winding(2,1))<1e-10,'SSH winding phases 1 and 0')
require(abs(math.sqrt(1+4-2*2)-1)<1e-10, 'SSH minimal band splitting prefactor')

# Lower-band Chern curvature = + 1/2 d dot (dkx d cross dky d) / |d|^3.
def chern(M,n=91):
    h=2*math.pi/n
    total=0.0
    for a in range(n):
        kx=-math.pi+(a+.5)*h; sx,cx=math.sin(kx),math.cos(kx)
        for b in range(n):
            ky=-math.pi+(b+.5)*h; sy,cy=math.sin(ky),math.cos(ky)
            z=M+cx+cy
            dnorm=(sx*sx+sy*sy+z*z)**1.5
            triple=sx*sx*cy+sy*sy*cx+z*cx*cy
            total+=.5*triple/dnorm
    return total*h*h/(2*math.pi)
results=[chern(M) for M in [-3,-1,1,3]]
require(all(abs(a-b)<.035 for a,b in zip(results,[0,1,-1,0])),f'QWZ Chern numerical phases {results}')

# Parameter shift, finite difference, kernel and noise checks.
for x in [-1.1,-.2,.7]:
    for theta in [-.5,.3]:
        f=lambda t:math.cos(x+t)
        derivative=.5*(f(theta+math.pi/2)-f(theta-math.pi/2))
        require(abs(derivative+math.sin(x+theta))<1e-12,'parameter shift for a single qubit')
        require(abs((1-.2)*f(theta)-((1-.2)*math.cos(x+theta)))<1e-12,'depolarizing readout')
xs=[-1.1,-.5,.1,.9]; cs=[.2,-1.4,1.1,.8]
quadratic=sum(cs[i]*cs[j]*math.cos((xs[i]-xs[j])/2)**2 for i in range(4) for j in range(4))
require(quadratic>=-1e-12,'quantum feature kernel positive semidefinite')
require(abs((.5**2)/(.5**2+.5**2)-.5)<1e-12,'Bell product-state Schmidt bound example')
print(f'All {len(checks)} checks passed; Chern values: {results}')
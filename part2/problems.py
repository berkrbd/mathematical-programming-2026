"""NIST model definitions and analytical Jacobians. NIST .dat files: y then x."""
from pathlib import Path
import re
import numpy as np

SPECS = {
    'DanWood': (6, [1,5], [.7,4], [.76886226176,3.8604055871], .0043173084083),
    'Gauss1': (250, [97,.009,100,65,20,70,178,16.5], [94,.0105,99,63,25,71,180,20],
        [98.778210871,.010497276517,100.48990633,67.481111276,23.129773360,71.994503004,178.99805021,18.389389025], 1315.8222432),
    'Hahn1': (236, [10,-1,.05,-1e-5,-.05,.001,-1e-6], [1,-.1,.005,-1e-6,-.005,.0001,-1e-7],
        [1.0776351733,-.12269296921,.0040863750610,-1.4262662514e-6,-.0057609940901,.00024053735503,-1.2314450199e-7], 1.5324382854),
}


def load_data(name, directory):
    """Read NIST text, including split exponent notation such as 2.138 E0."""
    lines = (Path(directory) / (name + '.dat')).read_text().splitlines()
    start = next(i for i, line in enumerate(lines) if re.match(r'^\s*Data:\s*y\s+x\s*$', line, re.I))
    rows = []
    for line in lines[start+1:]:
        line = re.sub(r'(?<=\d)\s+(?=[Ee][+-]?\d)', '', line.strip())
        if line:
            rows.append([float(v) for v in line.split()])
    data = np.asarray(rows)
    if data.shape != (SPECS[name][0],2) or not np.all(np.isfinite(data)):
        raise ValueError(f'{name}: unexpected data dimensions or values')
    return data[:,1], data[:,0]


def danwood(b, x):
    power = x**b[1]
    return b[0]*power, np.column_stack((power,b[0]*power*np.log(x)))


def gauss1(b, x):
    e1 = np.exp(-b[1]*x)
    u, v = x-b[3], x-b[6]
    e2, e3 = np.exp(-(u/b[4])**2), np.exp(-(v/b[7])**2)
    h = b[0]*e1+b[2]*e2+b[5]*e3
    J = np.column_stack((e1,-b[0]*x*e1,e2,2*b[2]*u/b[4]**2*e2,
                         2*b[2]*u**2/b[4]**3*e2,e3,2*b[5]*v/b[7]**2*e3,
                         2*b[5]*v**2/b[7]**3*e3))
    return h,J


def hahn1(b, x):
    P = b[0]+b[1]*x+b[2]*x**2+b[3]*x**3
    Q = 1+b[4]*x+b[5]*x**2+b[6]*x**3
    h = P/Q
    J = np.column_stack((1/Q,x/Q,x**2/Q,x**3/Q,-P*x/Q**2,-P*x**2/Q**2,-P*x**3/Q**2))
    return h,J


MODELS = {'DanWood':danwood, 'Gauss1':gauss1, 'Hahn1':hahn1}


def problem(name, directory):
    x,y = load_data(name,directory)
    model = MODELS[name]
    return lambda b:model(b,x)[0]-y, lambda b:model(b,x)[1], x,y


def check_jacobian(name, beta, x):
    """Complex-step numerical derivative check; models are analytic locally."""
    model = MODELS[name]
    beta = np.array(beta,dtype=float)
    J = model(beta,x)[1]
    numeric = np.empty_like(J)
    for j in range(len(beta)):
        z = beta.astype(complex)
        z[j] += 1e-24j
        numeric[:,j] = model(z,x)[0].imag / 1e-24
    return float(np.max(np.linalg.norm(J-numeric,axis=0)/np.maximum(1,np.linalg.norm(numeric,axis=0))))

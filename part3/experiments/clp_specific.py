"""CLP C API adapter for standard 32-bit CoinBigIndex builds."""
import ctypes as ct
from ctypes.util import find_library
from time import perf_counter
import numpy as np

def solve_clp(A,b,c,l,u,method='dual',presolve=True,tolerance=1e-7,time_limit=60, scaling=None, primal_tol=None, dual_tol=None):
    lib=ct.CDLL(find_library('Clp') or 'libClp.so.1')
    P=ct.c_void_p; I=ct.c_int; D=ct.c_double
    IP=ct.POINTER(I); DP=ct.POINTER(D)
    def bind(name,restype,*args):
        f=getattr(lib,name); f.restype=restype; f.argtypes=args; return f
    new=bind('Clp_newModel',P); delete=bind('Clp_deleteModel',None,P)
    optnew=bind('ClpSolve_new',P); optdelete=bind('ClpSolve_delete',None,P)
    load=bind('Clp_loadProblem',None,P,I,I,IP,IP,DP,DP,DP,DP,DP,DP)
    solve=bind('Clp_initialSolveWithOptions',I,P,P)
    A=A.tocsc(); A.eliminate_zeros(); A.sort_indices()
    def ip(a): return np.ascontiguousarray(a,dtype=np.int32).ctypes.data_as(IP)
    def dp(a): return np.ascontiguousarray(a,dtype=np.float64).ctypes.data_as(DP)
    start=perf_counter(); model=new(); options=optnew()
    try:
        load(model,len(c),len(b),ip(A.indptr),ip(A.indices),dp(A.data),dp(l),dp(u),dp(c),dp(b),dp(b))
        bind('Clp_setLogLevel',None,P,I)(model,0)
        if scaling is not None: bind('Clp_scaling',None,P,I)(model,scaling)
        for name,val in [('Clp_setPrimalTolerance',primal_tol if primal_tol is not None else tolerance),('Clp_setDualTolerance',dual_tol if dual_tol is not None else tolerance),('Clp_setMaximumSeconds',time_limit)]: bind(name,None,P,D)(model,val)
        bind('ClpSolve_setSolveType',None,P,I,I)(options,{'dual':0,'primal':1,'barrier':3}[method],-1)
        bind('ClpSolve_setPresolveType',None,P,I,I)(options,0 if presolve else 1,-1)
        t=perf_counter(); solve(model,options); runtime=perf_counter()-t
        status=bind('Clp_status',I,P)(model)
        x=np.ctypeslib.as_array(bind('Clp_primalColumnSolution',DP,P)(model),shape=(len(c),)).copy() if status==0 else None
        nit=bind('Clp_numberIterations',I,P)(model)
        return x,status,nit,perf_counter()-start,runtime
    finally:
        optdelete(options); delete(model)

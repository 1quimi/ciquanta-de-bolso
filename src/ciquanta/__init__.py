"""Ciquanta de Bolso — simulador de um computador quântico portátil de 2 qubits
baseado em centro NV em diamante (spin eletrônico + spin nuclear do 14N)."""

__version__ = '0.1.0'

from .nvsim import (Sim, energies, f_e, f_n, initial_rho, populations,  # noqa: E402,F401
                    gauss_nodes, sigma_from_T2s)

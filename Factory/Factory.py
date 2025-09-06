import os
import Molecule as mol
import Rems as rems
import Basis as bs
import AuxBasis as auxbs
import Input as inpt
from Machine import Machine

FUNCTIONAL = 'HF'

class Factory:
    """ A Factory uses several Machine objects, each of which 
    produces a single QChem input, to generate a compound input.
    """

    def __init__(self, molecules, bases, excited_params):
        """ Create a Factory where grand inputs (i.e. a compound 
        input file containing all individual inputs) will 
        be generated for every molecule in MOLECULES, and 
        for every basis in BASES. The EXCITED_PARAMS are formatted 
        as follows:
        """
        self.molecules      = molecules
        self.bases          = bases
        self.excited_params = excited_params


    def generate_product(self, molecule, basis, name = 'Unknown'):
        """ Return a Product, which contains the GRAND_INPUT for 
        a single MOLECULE and BASIS, with an associated NAME. 
        """
        # DEBUG print("Generating input file")

        #% Define the calculations you want to run with the classes %# 
        calc = Ground(molecule, basis, unrestrct = False)
        grand_input  = calc.input_to_str() + '@@@\n\n'
        
        calc = RIMP2_OPT(molecule, basis, self.excited_params, unrestrct = False)
        grand_input += calc.input_to_str() 

        return Product(name, grand_input)

    def prepare_folder(self):
        if not os.path.isdir("./../Inputs"):
            os.system("mkdir ./../Inputs")

    def product_to_file(self, product):
        """ Write a PRODUCT's GRAND_INPUT to a file ./Inputs/PRODUCT.NAME """
        # DEBUG print("Writting input to file")

        filename = './../Inputs/{}.in'.format(product.name)
        the_file = open(filename, 'w+')
        the_file.write(product.dump_to_str())
        the_file.close()

    def turn_on(self):
        """ Turn on the Factory and start cranking out input files. """
        # DEBUG print("Turning on the gears...")

        for the_molecule in self.molecules:
            for the_basis in self.bases:
                name = the_molecule[-2] + '_' + the_basis[-1]
                product = self.generate_product(the_molecule, the_basis, name)
                self.product_to_file(product)

    def clean_up(self):
        """ Clean up the directory of hidden input file clutter, output files, 
        the pycache, and swp files """
        # DEBUG print("Cleaning up the directory.")

        os.system("find -type f -name '*qcin*' -delete")
        os.system("find -type f -name '*swp*' -delete")
        os.system("find -type f -name '*out*' -delete")
        os.system("rm -r __pycache__")


class Product:
    """ A Product contains a single GRAND_INPUT with an associated 
    NAME.
    """
    def __init__(self, name, grand_input):
        self.name = name
        self.grand_input = grand_input

    def dump_to_str(self):
        return self.grand_input

""" Refer to the parent class (Machine) for documentation of the next four 
classes.
"""

###########################################################################

class Ground(Machine):
    def __init__(self, molecule, basis, unrestrct = True, freeze = True):
        implemented        = True
        self.molecule_inst = molecule
        self.basis_inst    = basis
        self.unrestricted  = unrestrct
        self.frozen_core   = freeze
        self.input         = ''

        self.generate_input()


    def generate_input(self):
        the_comment = '$comment\n  Plain old SCF on the ground state.\n$end\n\n'
        the_dirs = {'METHOD'                  :  FUNCTIONAL,
                    'UNRESTRICTED'            :  str(self.unrestricted),
                    'BASIS'                   : 'GEN',
                    'PURECART'                : '11111',
                    'SYMMETRY'                : 'FALSE',
                    'SYM_IGNORE'              : 'TRUE', 
                    'GEN_SCFMAN'              : 'TRUE',
                    'SCF_ALGORITHM'           : 'DIIS_GDM',
                    'SCF_CONVERGENCE'         : '8',
                    'MAX_SCF_CYCLES'          : '200',
                    'INTERNAL_STABILITY'      : 'TRUE',
                    'INTERNAL_STABILITY_ITER' : '10',
                    'INTERNAL_STABILITY_DAVIDSON_ITER' : '250',
                    'MEM_TOTAL'               : '8000',
                    'MEM_STATIC'              : '200',
                    'THRESH'                  : '14'}
       
        the_mol    = mol.Molecule(self.molecule_inst)
        the_basis  = bs.Basis(self.basis_inst[0], self.basis_inst[1])
        the_rems   = rems.Rems(the_dirs)
        
        self.input = inpt.Input(the_mol, the_rems, the_basis, the_comment)


    def input_to_str(self):
        return self.input.write_to_str()


class RIMP2_OPT(Machine):
    def __init__(self, molecule, basis, params, unrestrct = True, freeze = True):
        implemented         = True
        self.molecule_inst  = molecule
        self.basis_inst     = basis
        self.params         = params  # Excited state parameters
        self.unrestricted   = unrestrct
        self.frozen_core    = freeze
        self.input          = ''

        self.generate_input()


    def generate_input(self):
        the_comment = '$comment\n  Optimization of the MP2 structure.\n$end\n\n'
        the_dirs = {'JOBTYPE'                 : 'OPT',
                    'METHOD'                  : 'RIMP2',
                    'UNRESTRICTED'            :  str(self.unrestricted),
                    'BASIS'                   : 'GEN',
                    'AUX_BASIS'               : 'GEN',
                    'PURECART'                : '111',
                    'SYMMETRY'                : 'FALSE',
                    'SYM_IGNORE'              : 'TRUE', 
                    'SCF_GUESS'               : 'READ',
                    'MAX_SCF_CYCLES'          : '200',
                    'GEN_SCFMAN'              : 'TRUE',
                    'GEN_SCFMAN_FINAL'        : 'TRUE',
                    'N_FROZEN_CORE'           : '0',
                    'N_FROZEN_VIRTUAL'        : '0',
                    'MEM_TOTAL'               : '8000',
                    'MEM_STATIC'              : '200',
                    'THRESH'                  : '14'}
        
        the_mol     = mol.Molecule(self.molecule_inst)
        if (self.unrestricted):
            the_mol.modify_charge(self.params[0])
            the_mol.modify_multiplicity(self.params[1])

        the_basis     = bs.Basis(self.basis_inst[0], self.basis_inst[1])
        the_rems      = rems.Rems(the_dirs)

        self.input = inpt.Input(the_mol, the_rems, the_basis, the_comment)


    def input_to_str(self):
        return self.input.write_to_str()

molecules  = [
              [0, 1, 'benzaldehyde', []],
              [0, 1, 'butadiene', []],
              [0, 1, 'C2H2', []],
              [0, 1, 'C2H4', []],
              [0, 1, 'C2H6', []],
              [0, 1, 'C2N2', []],
              [0, 1, 'C6H6', []],
              [0, 1, 'CCl3F', []],
              [0, 1, 'CF3SF5', []],
              [0, 1, 'CH3Cl', []],
              [0, 1, 'CH4', []],
              [0, 1, 'Cl2', []],
              [0, 1, 'CO2', []],
              [0, 1, 'CO', []],
              [0, 1, 'CS2', []],
              [0, 1, 'CSO', []],
              [0, 1, 'F2', []],
              [0, 1, 'FH', []],
              [0, 1, 'furan', []],
              [0, 1, 'glycine', []],
              [0, 1, 'H2CO', []],
              [0, 1, 'HCN', []],
              [0, 1, 'HCOOH', []],
              [0, 1, 'HFCO', []],
              [0, 1, 'MeOH', []],
              [0, 1, 'N2', []],
              [0, 1, 'N2O', []],
              [0, 1, 'NH3', []],
              [0, 1, 'OH2', []],
              [0, 1, 'PF3', []],
              [0, 1, 'PF5', []],
              [0, 1, 'PH3', []],
              [0, 1, 'POF3', []],
              [0, 1, 'pyrrole', []],
              [0, 1, 'SF4', []],
              [0, 1, 'SF5Cl', []],
              [0, 1, 'SF6', []],
              [0, 1, 'SH2', []],
              [0, 1, 'SiBr4', []],
              [0, 1, 'SiCl4', []],
              [0, 1, 'SiF4', []],
              [0, 1, 'SiH4', []],
              [0, 1, 'SO2', []]
             ]

bases      = [
              [{'H':  ['cc-pVTZ', False, True, 'RIMP2-cc-pVTZ'], 
                'Be': ['cc-pCVTZ', False, True, 'AutoAux-cc-pCVTZ'], 
                'C':  ['cc-pCVTZ', False, True, 'AutoAux-cc-pCVTZ'], 
                'N':  ['cc-pCVTZ', False, True, 'AutoAux-cc-pCVTZ'], 
                'O':  ['cc-pCVTZ', False, True, 'AutoAux-cc-pCVTZ'], 
                'F':  ['cc-pCVTZ', False, True, 'AutoAux-cc-pCVTZ'],
                'Si': ['cc-pCVTZ', False, True, 'AutoAux-cc-pCVTZ'], 
                'P':  ['cc-pCVTZ', False, True, 'AutoAux-cc-pCVTZ'], 
                'S':  ['cc-pCVTZ', False, True, 'AutoAux-cc-pCVTZ'],
                'Cl': ['cc-pCVTZ', False, True, 'AutoAux-cc-pCVTZ'],
                }, 'cc-pCV3Z']
             ]

excited_params = [1, 2, '2 1 \n  2']

factory = Factory(molecules, bases, excited_params)
factory.prepare_folder()
factory.turn_on()
factory.clean_up()

import Molecule as mol
import Rems as rems
import Basis as bs

class Input:
    def __init__(self, the_mol, the_rem, the_basis, the_desc = '', special = ''):
        self.molecule     = the_mol
        self.rems         = the_rem
        self.basis        = the_basis
        self.description  = the_desc
        self.special      = special

        self.full_input = ''
        self.add_description()
        self.add_molecule()
        self.add_rems()
        if special:
            self.add_special()
        self.add_basis()

    def add_description(self):
        implemented = True
        robustified = False
        self.full_input += self.description


    def add_molecule(self):
        implemented = True
        robustified = False
        self.full_input += self.molecule.write_to_QChem_str()


    def add_rems(self):
        implemented = True
        robustified = False
        self.full_input += self.rems.write_to_QChem_str()


    def add_special(self):
        implemented = True
        robustified = False
        self.full_input += self.special


    def add_basis(self):
        implemented = True
        robustified = False
        self.full_input += self.basis.write_to_QChem_str()


    def write_to_str(self):
        return self.full_input

    def write_to_file(self):
        implemented = False
        robustified = False
        filename = '{}_{}.in'.format(self.molecule.name, self.basis.description)
        the_file = open(filename, 'w+')
        the_file.write(self.full_input)
        the_file.close()


# Basis set decontracter
# Author: Juanes
# Last edit date: 03/03/2021

import requests

atomic_number = { 'H' : 1,  'He' : 2,  'Li' : 3,  'Be' : 4,   'B' : 5, 
                  'C' : 6,   'N' : 7,   'O' : 8,   'F' : 9,  'Ne' : 10,
                 'Na' : 11, 'Mg' : 12, 'Al' : 13, 'Si' : 14,  'P' : 15,
                 'S'  : 16, 'Cl' : 17, 'Ar' : 18}

class Basis:
    """ A Basis contains a list of objects of class Element, which are 
    initiated according to instructions in the CONSTRUCTION. A basis 
    has an optional DESCRIPTION and a boolean to know whether to add 
    a GHE to tthe output strings.
    """

    def __init__(self, construction, description = 'Unknown', GHe = False):
        """ Create a Basis with the given CONSTRUCTION and DESCRIPTION. """
        self.description = description
        self.GHe         = GHe
        self.elements    = []

        for the_element in construction:
            instructions = construction[the_element]
            new_element  = Element(the_element, instructions[0], instructions[1])
            if instructions[2]:
                new_element.import_auxbasis(instructions[3])
            self.elements += [new_element]
   

    def describe(self):
        """ Returns a str that contains a brief description of the basis.
        """

        description = '$comment\n'
        for the_element in self.elements:
            description += '{}\n'.format(the_element.description)
        description += '$end\n\n'

        return description 
   

    def write_to_QChem_str(self):
        """ Returns a str that contains the properly-formatted $basis 
        section for a QChem input.
        """

        coefficients = '$basis\n'
        for the_element in self.elements:
            coefficients += '{}    0\n{}\n'.format(the_element.symbol, the_element.basis)
            coefficients += '****\n'
        coefficients += '$end\n\n'

        if self.elements[0].aux_basis:
            coefficients += '$aux_basis\n'
            for the_element in self.elements:
                coefficients += '{}    0\n{}\n'.format(the_element.symbol, the_element.aux_basis)
                coefficients += '****\n'
            coefficients += '$end\n\n'

        return coefficients

class Element:
    """ An Element has a SYMBOL and a BASIS set to be used 
    for it in a calculation. There's the option to 
    DECONTRACT the basis when writting it to a str. 
    """

    def __init__(self, symbol, basis, decontract = False):
        self.symbol     = symbol
        self.atomic_num = atomic_number[symbol]
        self.basis      = basis
        self.decontract = decontract
        
    def import_basis(self):
        """ Imports the BASIS for the Element according to 
        it's ATOMIC_NUM from the Basis Set Exchange. It stores 
        the whole thing in RAW_DATA.
        """

        basis_file    = open("/home/juanes/Farm/basis/{}/{}.basis".format(self.basis, self.symbol))
        self.raw_data = basis_file.read()
        basis_file.close()

    def import_auxbasis(self, aux_basis):
        self.aux_basis       = aux_basis

    def contracted_basis(self):
        implemented = True
        return self.raw_data[:]

    def decontracted_basis(self):
        implemented  = False
        processed_data = self.contracted_basis().split()[2:] + ['END']
        decontracted_basis = {}
        valid_angular_momenta = ['S', 'P', 'D', 'F', 'G', 'H', 'I']
        
        # Storing each unique coefficient in a list, for which the 
        # angular momenta is the key in the DECONTRACED_BASIS dict.
        c = 0
        while processed_data[c] != 'END':
            if processed_data[c] in valid_angular_momenta:
                the_ang_momenta = processed_data[c]
                if not the_ang_momenta in decontracted_basis.keys():
                    decontracted_basis[the_ang_momenta] = []
                
                # Re-using this name here for convenience
                the_ang_momenta = decontracted_basis[the_ang_momenta]
                c += 3
                while isfloat(processed_data[c]):
                    the_exponent = float(processed_data[c])
                    if not the_exponent in the_ang_momenta:
                        the_ang_momenta += [the_exponent]

                    c += 2
        
        output = '{}   0\n'.format(self.symbol)

        # Sorting the coefficients
        for ang_momenta in decontracted_basis:
            the_ang_momenta = decontracted_basis[ang_momenta]
            the_ang_momenta = sorted(the_ang_momenta, key = float, reverse = True)

            for the_exponent in the_ang_momenta:
                output += '{}   1   1.00\n'.format(ang_momenta)
                output += '{:14f}'.format(the_exponent)
                output += '               1.0000000\n'
    
        return output


    def write_description(self):
        self.description  = '  {:>2}: {}'.format(self.symbol, self.basis)
        if self.decontract:
            self.description += ' (decontracted)'

def isfloat(value):
  try:
    float(value)
    return True
  except ValueError:
    return False


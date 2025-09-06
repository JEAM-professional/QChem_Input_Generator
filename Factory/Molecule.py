# Molecule class
# Author: Juanes
# Last edit date: 05/03/2021

import requests

class Molecule:
    """ A Molecule, with an optional NAME, is initiated 
    according to a set of INSTRUCTIONS (see __init__ for 
    proper formatting.)
    """
    def __init__(self, instructions):
        """ Create a new Molecule THE_NAME. It'll store the 
        CHARGE, MULTIPLICITY, and atomic COORDINATES according 
        to a list of list INSTRUCTIONS.:

        >>> the_instructions = 

        """
        self.charge       = instructions[0]
        self.multiplicity = instructions[1]
        self.name         = instructions[2]
        self.coordinates  = {}

        if not instructions[3]:
            self.import_molecule()
        else:
            print("WARNING: Assuming {} Molecule was passed in list format.")
            for atom in instructions[2]:
                self.add_atom(atom[0], atom[1], atom[2], atom[3])

        self.output = ''


    def add_atom(self, the_atom, x_coor, y_coor, z_coor):
        the_coords = Vector(x_coor, y_coor, z_coor)
        if not the_atom in self.coordinates.keys():
            self.coordinates[the_atom] = [the_coords]
        else:
            for the_vec in self.coordinates[the_atom]:
                if the_vec.check_equivalence(the_coords):
                    raise ValueError('Superimposed atom!')
            
            self.coordinates[the_atom] += [the_coords]


    def import_molecule(self):
        geometry_file     = open("/define/where/your/geos/are/{}.geo".format(self.name))
        lines             = geometry_file.readlines()
        for atom in lines:
            info = atom.split()
            self.add_atom(info[0], float(info[1]), float(info[2]), float(info[3]))
        geometry_file.close()


    def modify_charge(self, value):
        self.charge = value


    def modify_multiplicity(self, value):
        self.multiplicity = value


    def write_to_QChem_str(self):
        output = '$molecule\n'
        output += '  {}   {}\n'.format(str(self.charge), str(self.multiplicity))
        for the_atom in self.coordinates:
            for the_coordinate in self.coordinates[the_atom]:
                output += '  {}{}\n'.format(the_atom, the_coordinate.unpack_as_str())

        output += '$end\n\n'
        return output


class Vector:
    def __init__(self, x = 0.0, y = 0.0, z = 0.0):
        self.x = x
        self.y = y
        self.z = z

    def check_equivalence(self, other_vector):
        if self.x == other_vector.getX(): 
            if self.y == other_vector.getY(): 
                if self.z == other_vector.getZ():
                    return True
        
        return False

    def getX(self):
        return self.x

    def getY(self):
        return self.y

    def getZ(self):
        return self.z

    def unpack_as_str(self):
        return '{:>9.4f}   {:>9.4f}   {:>9.4f}'.format(self.getX(), self.getY(), self.getZ())


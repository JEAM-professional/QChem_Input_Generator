# REMS class
# Author: Juanes
# Last edit date: 02/03/2021

####################################################################################

# Description: A rem section with DIRECTIVES 

####################################################################################

class Rems:
    def __init__(self, the_directives = {}):
        self.directives = the_directives

    
    def add_directive(self, variable, value):
        if variable in self.directives.keys():
            raise ValueError('This REM has already been specified!')
        else:
            self.directives[variable.upper()] = value.upper()

    
    def write_to_QChem_str(self):
        output = '$rem\n'
        for variable in self.directives:
            output += '  {:<20} {}\n'.format(variable.upper(), self.directives[variable].upper())

        output += '$end\n\n'
        return output

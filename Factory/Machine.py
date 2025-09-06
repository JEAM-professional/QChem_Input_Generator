import Molecule as mol
import Rems as rems
import Basis as bs
import Input as inpt

class Machine:
    def __init__(self, *args, **kwargs):
        self.implemented = False

    def generate_input(self):
        implemented = True

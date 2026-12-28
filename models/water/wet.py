"""contact.py under a name nobody else has (the truck and the crane bring a contact.py of their own).      from wet import contact,foot,tyre,rim,pushes,boots,cut"""
import os,sys,importlib.util as _u
if '_water_contact' not in sys.modules:
    _s=_u.spec_from_file_location('_water_contact',os.path.join(os.path.dirname(os.path.abspath(__file__)),'contact.py'));_m=_u.module_from_spec(_s);sys.modules['_water_contact']=_m;_s.loader.exec_module(_m)
_m=sys.modules['_water_contact']
from _water_contact import *
from _water_contact import hook

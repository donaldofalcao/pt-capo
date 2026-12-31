import os
from pt_capo import pt_capo

if __name__ == '__main__':
    debug_mode = os.environ.get('FLASK_DEBUG', '0') == '1'
    pt_capo.run(debug=debug_mode)

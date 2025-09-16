import importlib.util
import warnings

def load_lumapi():
    lumapi_path = r"C:\Program Files\Lumerical\v251\api\python\lumapi.py"
    warnings.filterwarnings("ignore", category=SyntaxWarning)

    spec = importlib.util.spec_from_file_location("lumapi", lumapi_path)
    lumapi = importlib.util.module_from_spec(spec)

    spec.loader.exec_module(lumapi)

    return lumapi





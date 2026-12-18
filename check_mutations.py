"""Exercise the normal command on two single-edit corruptions in an isolated copy."""

import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


def run_case(directory, label, expected, diagnostic):
    result = subprocess.run([sys.executable, '-I', '-B', '-O', 'verify.py'], cwd=directory,
                            capture_output=True, text=True)
    output = result.stdout if expected == 0 else result.stderr
    if (result.returncode != expected or diagnostic not in output
            or (expected and 'All certificates passed.' in result.stdout)):
        raise RuntimeError(f'{label}: exit {result.returncode}\n{result.stdout}{result.stderr}')
    print(f'{label}: exit {result.returncode}: {output.strip().splitlines()[-1]}', flush=True)


def main():
    source = Path(__file__).resolve().parent
    script = (source / 'verify.py').read_bytes()
    certificate = (source / 'DEGREE9.json').read_bytes()
    sign = b'(-pow(3, -1, PRIME))'
    coefficient = b'"0000 0000 0123 1302 1313 2013 2323 3102 3113": "1"'
    if script.count(sign) != 1 or certificate.count(coefficient) != 1:
        raise ValueError('Each mutation needs a unique target')
    with TemporaryDirectory(prefix='bio1-', dir=os.environ.get('TMPDIR')) as temporary:
        directory = Path(temporary)
        print(f'Isolated verification in {directory}', flush=True)
        program = directory / 'verify.py'
        artifact = directory / 'DEGREE9.json'
        program.write_bytes(script)
        artifact.write_bytes(certificate)
        run_case(directory, 'Unmodified', 0, 'All certificates passed.')
        program.write_bytes(script.replace(sign, b'pow(3, -1, PRIME)'))
        run_case(directory, 'Reversed cubic sign', 1, 'ArithmeticError: gamma Hessian zz at D=1')
        program.write_bytes(script)
        artifact.write_bytes(certificate.replace(coefficient, coefficient[:-2] + b'-1"'))
        run_case(directory, 'Changed coefficient', 1, 'ArithmeticError: DEGREE9.json differs')


if __name__ == '__main__':
    main()

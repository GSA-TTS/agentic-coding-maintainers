# Candidate builder inputs — execution qualification pending

The only backend is `hatchling==1.33.0`. Runtime dependencies and optional
dependencies are empty. Application code uses only the standard library.

`build-requirements.lock` is copied from primary-reviewed lock text, not generated
by this worker. The primary reports resolving eleven universal wheels using
credential-free disposable Docker, binary-only downloads, and checking every full
SHA-256 against version-specific PyPI metadata. The lock covers build 1.6.1,
Hatchling 1.33.0, pytest 9.2.0 and their selected transitive tool dependencies.
No wheels or private wheelhouse records are copied here. The identity binds the
lock digest separately from recipe and source inputs. Initial qualification is
CPython 3.12 only; other interpreters/platforms remain unsupported pending proof.
Resolution and hash review are not actual build/test qualification.

## Explicit sandbox build environment

Prepare a dedicated environment **outside the source tree**, using CPython 3.12.
Download is a separate, authorized bootstrap operation; tests never install tools.
For an already reviewed offline wheelhouse, run in the sandbox:

```sh
python3.12 -I -B -m venv /sandbox/build-tools
/sandbox/build-tools/bin/python -I -B -m pip --isolated install \
  --no-index --only-binary=:all: --require-hashes \
  --find-links /sandbox/wheelhouse -r tools/packaging/build-requirements.lock
export WORKFLOWS_BUILD_PYTHON=/sandbox/build-tools/bin/python
python3 -I -B scripts/check-packaging.py
make check
bash scripts/core-quality-check.sh
```

The wrapper requires all eleven locked versions in a CPython 3.12 venv. Missing
configuration, tools, wrong versions or an unavailable interpreter fail with
UNVERIFIED/exit 3, never skip. Pytest runs once under that same interpreter with
cache disabled, plugin autoload disabled, no conftest/config discovery and ambient
PYTEST/PYTHON options removed. Pytest failure status is preserved. `--tools-only`
validates the environment without a second suite invocation; the core gate uses
this before Pyright's explicit `--pythonpath` resolves Hatchling from the venv.
Tool-version observation does not authenticate installed bytes: hash-checked
wheel installation and isolated execution remain separate evidence.

CI's existing check job downloads binary hash-locked wheels, then installs them
offline into its own RUNNER_TEMP venv. It exports only WORKFLOWS_BUILD_PYTHON,
not a replacement quality-tool PATH. Existing quality/scanner pins and runtime
dependencies are unchanged. Make invokes the wrapper and its control-flow suite
once in test-rest; the existing two-job required aggregator is unchanged.

No uv installation or uv lock/qualification is claimed. The worker did not
download, install or execute any dependency.

The existing repository quality-tool versions/scanner approvals are unchanged.
No Nexus dependency, optional extra, configuration or invocation is supported.
Do not publish or assert reproducibility until the primary has completed the
locked-builder experiment and retained all outer artifact digests.

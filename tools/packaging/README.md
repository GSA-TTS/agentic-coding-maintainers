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

In the sandbox only, install the reviewed wheelhouse with `pip install --no-index
--find-links <offline-wheelhouse> --require-hashes -r tools/packaging/build-requirements.lock`.
No uv installation or uv lock/qualification is claimed. The worker did not
download, install or execute any dependency.

The existing repository quality-tool versions/scanner approvals are unchanged.
No Nexus dependency, optional extra, configuration or invocation is supported.
Do not publish or assert reproducibility until the primary has completed the
locked-builder experiment and retained all outer artifact digests.

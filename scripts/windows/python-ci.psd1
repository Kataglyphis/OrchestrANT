# The hub's Invoke-PythonCiBuild.ps1 settings; ExtraPaths and BanditExcludes must equal scripts/linux/ci_static_analysis.sh.
@{
    PackageName        = 'orchestrant'
    FreeThreadedExtras = 'test'
    ExtraPaths         = @('benchmarks', 'frontend', 'bench', 'examples')
    BanditExcludes     = 'tests,.venv,.venv_static_analysis,ExternalLib,third_party,archive,docs/test_results,benchmarks/tests'
    # setup.py builds orchestrant._oxidant from native/ and third_party/OxidANT, which the sdist does not carry.
    BinaryWheelSource  = 'checkout'
    DataLocks          = @('resources/models/models.lock')
}

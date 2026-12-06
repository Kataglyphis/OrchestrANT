OrchestrANT Documentation
==============================

.. rst-class:: hero-section

The family's Python AI package and its LLM benchmark lab: camera pipelines, detection and system
metrics, and the template a new Python AI project copies its setup from.

.. grid:: 2
   :gutter: 2

   .. grid-item-card:: Getting started
      :link: getting-started
      :link-type: doc

      Install a package or the source, then run the tests and the static analysis.

   .. grid-item-card:: Overview
      :link: overview
      :link-type: doc

      What the package, the lab and the viewer each do, and how the repository is laid out.

   .. grid-item-card:: LLM endpoint benchmarking
      :link: benchmark
      :link-type: doc

      Run the benchmark lab against an endpoint and read its results.

   .. grid-item-card:: Language models
      :link: language-models
      :link-type: doc

      The models the lab measures, and how each is served.

   .. grid-item-card:: System monitoring
      :link: monitoring
      :link-type: doc

      System and GPU metrics, and their plots.

   .. grid-item-card:: Development and CI
      :link: development
      :link-type: doc

      Development notes, and the lanes CI runs (see also :doc:`ci`).

.. toctree::
   :maxdepth: 2
   :caption: Contents

   README
   getting-started
   overview
   benchmark
   language-models
   monitoring
   development
   ci
   CHANGELOG

Testing & Coverage
==================

Coverage Reports
----------------

* `HTML Coverage Report <_static/coverage/index.html>`_
* `XML Coverage Report <_static/coverage.xml>`_

Test Results
------------

View detailed test results for the image's Python, GIL and free-threaded:

* `Test Report <_static/test_results/pytest-report.html>`_
* `Free-threaded Test Report <_static/test_results/pytest-report-free-threaded.html>`_

The test reports include:

* Pass/fail status for each test
* Test duration
* Error messages and tracebacks
* Test summary statistics

Latest Markdown Test Report
---------------------------

.. include:: _static/pytest-report.md
   :parser: myst_parser.sphinx_

Indices and Tables
==================

* :ref:`genindex`
* :ref:`search`

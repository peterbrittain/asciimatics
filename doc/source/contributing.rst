Contributing
============

Getting started
---------------

So you want to join in?  Great!  There's a few ground rules...

#. Before you do anything else, read up on the design.

   * You should find all general background in these 4 classes: :py:obj:`.Screen`,
     :py:obj:`.Scene`, :py:obj:`.Effect` and :py:obj:`~renderers.Renderer`.
   * You will find more details on TUIs in these 3 classes: :py:obj:`.Frame`, :py:obj:`.Layout`
     and :py:obj:`.Widget`.

#. If writing a new Effect, consider why it can't be handled by a combination of a new
   Renderer and the :py:obj:`.Print` Effect.  For example, dynamic Effects such as
   :py:obj:`.Snow` depend on the current Screen state to render each new image.
#. Go the extra yard.  This project started on a whim to share the joy of someone starting out
   programming back in the 1980s.  How do you sustain that joy?  Not just by writing code that
   works, but by writing code that other programmers will admire.
#. Make sure that your code is `PEP-8 <https://www.python.org/dev/peps/pep-0008/>`_ compliant.
   Tools such as flake8 and pylint or editors like pycharm really help here.
#. Please run the existing unit tests against your new code to make sure that it still works
   as expected (see `Running The Tests`_ below).  In addition, if you are adding significant
   extra function, please write some new tests for your code.

If you're not quite sure about something, feel free to join us at
https://gitter.im/asciimatics/Lobby and share your ideas.

When you've got something you're happy with, please feel free to submit a pull request at
https://github.com/peterbrittain/asciimatics/pulls.

Setting Up A Development Environment
------------------------------------

Fork the repository on GitHub, then clone your fork over HTTPS (replace
``YOUR-USERNAME`` with your GitHub username):

.. code-block:: bash

    git clone https://github.com/YOUR-USERNAME/asciimatics.git
    cd asciimatics
    python -m venv venv

Activate the virtual environment on Linux or macOS:

.. code-block:: bash

    source venv/bin/activate

Or in Windows Command Prompt:

.. code-block:: bat

    venv\Scripts\activate.bat

From the checkout, install the development dependencies for both the tests and documentation:

.. code-block:: bash

    python -m pip install -r requirements/dev.txt

On Windows, also install the console dependency, as the test workflow does:

.. code-block:: bat

    python -m pip install pywin32

Run the tests and build the documentation from this environment so they use the source in
this checkout instead of a separately installed version of asciimatics.

Building The Documentation
--------------------------

After setting up the development environment, build the documentation from the checkout:

.. code-block:: bash

    cd doc
    ./build.sh

You can then view your new shiny documentation in the ``doc/build`` folder.  Return to
the repository root before running the tests.

Running The Tests
------------------

From the repository root, run the tests with the following:

.. code-block:: bash

    python -m unittest

On non-Windows systems, some tests are skipped when the terminal cannot provide the required
TTY capabilities.  If you are making changes to the Screen, run those tests in a compatible
terminal.  The Linux test job in GitHub Actions uses the following command to enable the TTY
tests and collect coverage:

.. code-block:: bash

    FORCE_TTY=Y TERM=xterm-256color python -m coverage run --source=asciimatics -m unittest

``FORCE_TTY`` enables the tests even when standard output is not attached to a terminal; it does
not supply the necessary terminal capabilities.  The Windows test job runs the coverage command
without these environment variables:

.. code-block:: bat

    python -m coverage run --source=asciimatics -m unittest

The same workflow checks the package with mypy.  To run that check locally:

.. code-block:: bash

    python -m pip install mypy
    python -m mypy asciimatics

See the `test workflow <https://github.com/peterbrittain/asciimatics/blob/master/.github/workflows/test.yml>`_
for the Python versions and test commands currently used in CI.

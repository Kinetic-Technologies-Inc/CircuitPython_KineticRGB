Introduction
============


.. image:: https://app.readthedocs.org/projects/circuitpython-kineticrgb/badge/?version=latest
    :target: https://circuitpython-kineticrgb.readthedocs.io/
    :alt: Documentation Status


.. image:: https://img.shields.io/discord/327254708534116352.svg
    :target: https://adafru.it/discord
    :alt: Discord


.. image:: https://github.com/Kinetic-Technologies-Inc/CircuitPython_KineticRGB/workflows/Build%20CI/badge.svg
    :target: https://github.com/Kinetic-Technologies-Inc/CircuitPython_KineticRGB/actions
    :alt: Build Status


.. image:: https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json
    :target: https://github.com/astral-sh/ruff
    :alt: Code Style: Ruff

CircuitPython driver for Kinetic Technologies 36-Channel KTD2061 and 12-Channel KTD2052 RGB LED driver IC families.

KTD2061 Series Overview
=======================
The KTD2061/60/59/58 are fully programmable current regulator for 12 RGBs LED Modules (36 LED channels).
Additionally, with its fade engine and BrightExtend™ technology, the color output and transitions are perfectly smooth.
With their three 4-wire multiplexed buses, they require only 4 wires for I2C interface (3.3V/SDA/SCL/GND)!
All EV Kits are perfectly compatiable with Adafruit's Stemma Cable.

KTD2052 Series Overview
=======================
The KTD2052 is a fully programmable current regulator for 4 RGB LED Modules (12 LED channels).
It also includes a programmable pattern generator that can store up to 8 patterns, minimizing I2C traffic.
Additionally, with its fade engine and BrightExtend™ technology, the color output and transitions are perfectly smooth.
With its 4-wire multiplexed bus, it requires only 4 wires for I2C interface (3.3V/SDA/SCL/GND)!
All EV Kits are perfectly compatible with Adafruit's Stemma Cable.


Tutorial with QTPY RP2040
=========================

Required Hardware
*****************

`Purchase Links <https://circuitpython-kineticrgb.readthedocs.io/en/latest/purchaselinks.html>`_

Individual Components:
----------------------

* Supported Kinetic RGB Driver Board
    * KTD2061/60/59/58
    * KTD2052A/B/C/D
* QTPY RP2040
* Stemma Cable
* USBA-USBC Cable
* PC

1. Follow the `Adafruit Circuit Python Guide <https://learn.adafruit.com/welcome-to-circuitpython/installing-circuitpython>`_
2. Install the Kinetic RGB library by copying kinetic_rgb.py onto the QTPY RP2040.
3. Connect your Kinetic Product to the QTPY RP2040 via Adafruit Stemma Cable.
4. Copy any of the below examples into code.py on your QTPY RP2040.

    a. `KTD2061 Series Basic Test`_
    b. `KTD2052 Series Basic Test`_
    c. `KTD2061 Series Simple Test <https://github.com/Kinetic-Technologies-Inc/CircuitPython_KineticRGB/blob/main/examples/kinetic_rgb_ktd2061_simpletest.py>`_
    d. `KTD2052 Series Simple Test <https://github.com/Kinetic-Technologies-Inc/CircuitPython_KineticRGB/blob/main/examples/kinetic_rgb_ktd2052_simpletest.py>`_

GUI (Graphical User Interface)
==============================
Both the KTD2052 and KTD2061 come with a GUI to control the part via the MCP2221A, should the user prefer that.
It controls the part by directly writing to the registers based on the user's input, allowing for a more bare-metal approach.

* `KTD2052 Control Panel <https://github.com/Kinetic-Technologies-Inc/CircuitPython_KineticRGB/releases/latest>`_
* `KTD2061 Control Panel <https://github.com/Kinetic-Technologies-Inc/CircuitPython_KineticRGB/releases/latest>`_


Usage Examples (QTPY RP2040)
============================

.. _ktd2061_series_basic_test:

KTD2061 Series Basic Test
*************************
.. code-block:: python

    import board
    import busio

    from kinetic_rgb import *
    from kinetic_rgb import KTD2061
    # from kinetic_rgb import KTD2060
    # from kinetic_rgb import KTD2059
    # from kinetic_rgb import KTD2058

    # Initialize the I2C bus
    i2c = busio.I2C(board.SCL1, board.SDA1, frequency=1000000)
    KineticRGB = KTD2061(i2c)
    # KineticRGB = KTD2060(i2c)
    # KineticRGB = KTD2059(i2c)
    # KineticRGB = KTD2058(i2c)

    KineticRGB.global_control(
        enable_mode=EnableMode.MODE_DAY,
        bright_ext=1,
        cool_ext=CoolExtendTemp.DEGREES_105C,
        fade_rate0=None,
    )
    print("Initialization complete")
    KineticRGB.set_color0(CommonColors.SKY_BLUE)
    KineticRGB.set_rgb_module_color_mix(KTD2061RGBModuleSelect.RGB_MODULE_ALL, 0, 0, 0)
    KineticRGB.set_rgb_module_to_on(KTD2061RGBModuleSelect.RGB_MODULE_ALL)

.. image:: https://github.com/Kinetic-Technologies-Inc/CircuitPython_KineticRGB/blob/main/docs/_static/KTD2061_BasicTest.png?raw=true
    :target: https://github.com/user-attachments/assets/d025db37-f2df-4e40-bc29-d68a1eb44c8c
    :alt: Click to view full Basic Test

KTD2061 Series Simple Test
**************************
`Simple Test <https://github.com/Kinetic-Technologies-Inc/CircuitPython_KineticRGB/blob/main/examples/kinetic_rgb_ktd2061_simpletest.py>`_

.. image:: https://github.com/Kinetic-Technologies-Inc/CircuitPython_KineticRGB/blob/main/docs/_static/KTD2061_SimpleTest.png?raw=true
    :target: https://github.com/user-attachments/assets/dce268cd-03fe-4993-92a4-960c919cba3b
    :alt: Click to view full Simple Test


.. _ktd2052_series_basic_test:

KTD2052 Series Basic Test
*************************
.. code-block:: python

    import board
    import busio

    from kinetic_rgb import *
    from kinetic_rgb import KTD2052A
    # from kinetic_rgb import KTD2052B
    # from kinetic_rgb import KTD2052C
    # from kinetic_rgb import KTD2052D

    # Initialize the I2C bus
    i2c = busio.I2C(board.SCL, board.SDA, frequency=1000000)
    KineticRGB = KTD2052A(i2c)
    # KineticRGB = KTD2052B(i2c)
    # KineticRGB = KTD2052C(i2c)
    # KineticRGB = KTD2052D(i2c)

    KineticRGB.global_control(
        enable_mode=EnableMode.MODE_DAY,
        bright_ext=1,
        cool_ext=CoolExtendTemp.DEGREES_105C,
        fade_rate0=None,
    )

    KineticRGB.set_rgbx_color(CommonColors.SkyBlue, KTD2052RGBModuleSelect.RGB_MODULE_ALL)

.. image:: https://github.com/Kinetic-Technologies-Inc/CircuitPython_KineticRGB/blob/main/docs/_static/KTD2052_BasicTest.png?raw=true
    :target: https://github.com/user-attachments/assets/57ab64c9-374e-459c-8f2f-47f96e9f7c90
    :alt: Click to view full Basic Test


KTD2052 Series Simple Test
**************************
`Simple Test <https://github.com/Kinetic-Technologies-Inc/CircuitPython_KineticRGB/blob/main/examples/kinetic_rgb_ktd2052_simpletest.py>`_

.. image:: https://github.com/Kinetic-Technologies-Inc/CircuitPython_KineticRGB/blob/main/docs/_static/KTD2052_SimpleTest.png?raw=true
    :target: https://github.com/user-attachments/assets/99d90483-77b8-4bec-8fd3-dbd7b111d4cf
    :alt: Click to view full Simple Test


Dependencies
=============
This driver depends on:

* `Adafruit CircuitPython <https://github.com/adafruit/circuitpython>`_
* `Bus Device <https://github.com/adafruit/Adafruit_CircuitPython_BusDevice>`_

Please ensure all dependencies are available on the CircuitPython filesystem.
This is easily achieved by downloading
`the Adafruit library and driver bundle <https://circuitpython.org/libraries>`_
or individual libraries can be installed using
`circup <https://github.com/adafruit/circup>`_.

Installing to a Connected CircuitPython Device with Circup
==========================================================

Make sure that you have ``circup`` installed in your Python environment.
Install it with the following command if necessary:

.. code-block:: shell

    pip3 install circup

With ``circup`` installed and your CircuitPython device connected use the
following command to install:

.. code-block:: shell

    circup install kinetic_rgb

Or the following command to update an existing version:

.. code-block:: shell

    circup update


Documentation
=============
API documentation for this library can be found on `Read the Docs <https://circuitpython-kineticrgb.readthedocs.io/>`_.

For information on building library documentation, please check out
`this guide <https://learn.adafruit.com/creating-and-sharing-a-circuitpython-library/sharing-our-docs-on-readthedocs#sphinx-5-1>`_.


Contributing
============

Contributions are welcome! Please read our `Code of Conduct
<https://github.com/Kinetic-Technologies-Inc/CircuitPython_KineticRGB/blob/HEAD/CODE_OF_CONDUCT.md>`_
before contributing to help this project stay welcoming.

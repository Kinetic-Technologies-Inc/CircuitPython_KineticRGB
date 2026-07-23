# SPDX-FileCopyrightText: 2017 Scott Shawcroft, written for Adafruit Industries
# SPDX-FileCopyrightText: Copyright (c) 2026 Alexander Huey for Kinetic Technologies, Inc.
#
# SPDX-License-Identifier: MIT
"""
`kinetic_rgb`
================================================================================

CircuitPython driver for Kinetic Technologies KTD2061 and KTD2052 RGB LED driver IC families.

* Author(s): Alexander Huey

Hardware
--------
* Kinetic Technologies `KTD2061 RGB LED Driver <https://www.kinet-ic.com/ktd2061/>`
    * Also support KTD2061 variants (KTD2058, KTD2059, KTD2060)
* Kinetic Technologies `KTD2052A RGB LED Driver <https://www.kinet-ic.com/ktd2052/>`
    * Also support KTD2052 variants (KTD2052B, KTD2052C, KTD2052D)


Software and Dependencies
-------------------------
* Adafruit CircuitPython firmware for the supported boards:
    https://circuitpython.org/downloads
* Adafruit's Bus Device library:
    https://github.com/adafruit/Adafruit_CircuitPython_BusDevice

Quick Start Usage Example
-------------------------
.. code-block:: python

    import board
    import busio
    from kinetic_rgb import KTD2061 # i2c addr 0x68
    # from kinetic_rgb import KTD2060 # i2c addr 0x6B
    # from kinetic_rgb import KTD2059 # i2c addr 0x6A
    # from kinetic_rgb import KTD2058 # i2c addr 0x69
    # from kinetic_rgb import KTD2052A # i2c addr 0x74, AutoBreathe Off
    # from kinetic_rgb import KTD2052B # i2c addr 0x74, AutoBreathe On
    # from kinetic_rgb import KTD2052C # i2c addr 0x75, AutoBreathe Off
    # from kinetic_rgb import KTD2052D # i2c addr 0x75, AutoBreathe On

    # Initialize the I2C bus
    i2c = busio.I2C(board.SCL, board.SDA, frequency=1000000)
    KineticRGB = KTD2061(i2c)

"""

__version__ = "0.0.0+auto.0"
__repo__ = "https://github.com/Kinetic-Technologies-Inc/Kinetic_CircuitPython_RGB.git"

# imports
try:
    # Circuit Python
    from adafruit_bus_device.i2c_device import I2CDevice

    _CIRCUITPYTHON = True
except ImportError:
    _CIRCUITPYTHON = False
    # TODO: MicroPython Support
    # from machine import I2C, Pin

# Defines what `from kinetic_rgb import *` includes
# Product Classes are intentionally omitted to conserve RAM
__all__ = [
    "EnableMode",
    "CoolExtend_Temp",
    "RGB_LED_Select",
    "FadeRate",
    "Common_Colors",
    "KTD2052_RegMap",
    "KTD2052_RGBModuleSelect",
    "KTD2052_PatternGenModes",
    "KTD2052_PatternTimeLen",
    "KTD2061_RegMap",
    "KTD2061_RGBModuleSelect",
]

"""RGB Configuration for sRGB LEDs."""
# RGB maximum current settings per LED Temperature Derating, Ipulse(max) & good White Color Balance
# or the Application's Brightness requirement.
# The sRGB color coordinates will be scaled by the below maximums.
_KTD2061_SERIES_RMAX = 120  # 120/8 = 15mA, limited to 60mA*25%=15mA red Ipulse, per Everbright
_KTD2061_SERIES_GMAX = 104  # 103/8 = 13mA, limited to 16mA up to Ta = 50C, per Everbright
_KTD2061_SERIES_BMAX = 128  # 128/8 = 16mA, limited to 16mA up to Ta = 50C, per Everbright

# In this case, 8mA is by brightness choice, but blue is increased for balance.
# Generally, the Everbright RGB can run as high as 15mA for red and 16mA for green and blue
# indefinitly up to Ta=50C, per the manufacturer's recommendations.
_KTD2052_SERIES_RMAX = 64  # 64/8 = 8mA
_KTD2052_SERIES_GMAX = 64  # 64/8 = 8mA
_KTD2052_SERIES_BMAX = 80  # 80/8 = 10mA

# Generate the scaled sRGB integer lists using floating-point precision
# Formulas are per Wikipedia sRGB descriptions
_SRGB_ALPHA = 0.04045
_SRGB_PHI = 12.92
_SRGB_GAMMA = 2.4
_KTD2061_SERIES_SRED_LST = [0]
_KTD2061_SERIES_SGRN_LST = [0]
_KTD2061_SERIES_SBLU_LST = [0]
_KTD2052_SERIES_SRED_LST = [0]
_KTD2052_SERIES_SGRN_LST = [0]
_KTD2052_SERIES_SBLU_LST = [0]
for i in range(1, 256):
    if i < 24:
        phi_scaled = (i / 255.0) / _SRGB_PHI
        _KTD2061_SERIES_SRED_LST.append(round(phi_scaled * _KTD2061_SERIES_RMAX))
        _KTD2061_SERIES_SGRN_LST.append(round(phi_scaled * _KTD2061_SERIES_GMAX))
        _KTD2061_SERIES_SBLU_LST.append(round(phi_scaled * _KTD2061_SERIES_BMAX))
        _KTD2052_SERIES_SRED_LST.append(round(phi_scaled * _KTD2052_SERIES_RMAX))
        _KTD2052_SERIES_SGRN_LST.append(round(phi_scaled * _KTD2052_SERIES_GMAX))
        _KTD2052_SERIES_SBLU_LST.append(round(phi_scaled * _KTD2052_SERIES_BMAX))
    else:
        gamma_pow = pow((i / 255.0 + _SRGB_ALPHA) / (1 + _SRGB_ALPHA), _SRGB_GAMMA)
        _KTD2061_SERIES_SRED_LST.append(round(gamma_pow * _KTD2061_SERIES_RMAX))
        _KTD2061_SERIES_SGRN_LST.append(round(gamma_pow * _KTD2061_SERIES_GMAX))
        _KTD2061_SERIES_SBLU_LST.append(round(gamma_pow * _KTD2061_SERIES_BMAX))
        _KTD2052_SERIES_SRED_LST.append(round(gamma_pow * _KTD2052_SERIES_RMAX))
        _KTD2052_SERIES_SGRN_LST.append(round(gamma_pow * _KTD2052_SERIES_GMAX))
        _KTD2052_SERIES_SBLU_LST.append(round(gamma_pow * _KTD2052_SERIES_BMAX))


""" KTD2061 Series Classes"""


class KTD2061_RegMap:
    REG_ID = 0x00
    REG_MONITOR = 0x01
    REG_CONTROL = 0x02
    REG_IRED0 = 0x03
    REG_IGRN0 = 0x04
    REG_IBLU0 = 0x05
    REG_IRED1 = 0x06
    REG_IGRN1 = 0x07
    REG_IBLU1 = 0x08
    REG_ISELA12 = 0x09
    REG_ISELA34 = 0x0A
    REG_ISELB12 = 0x0B
    REG_ISELB34 = 0x0C
    REG_ISELC12 = 0x0D
    REG_ISELC34 = 0x0E


class KTD2061_RGBModuleSelect:
    RGB_MODULE_A1 = 1
    RGB_MODULE_A2 = 2
    RGB_MODULE_A3 = 3
    RGB_MODULE_A4 = 4
    RGB_MODULE_B1 = 5
    RGB_MODULE_B2 = 6
    RGB_MODULE_B3 = 7
    RGB_MODULE_B4 = 8
    RGB_MODULE_C1 = 9
    RGB_MODULE_C2 = 10
    RGB_MODULE_C3 = 11
    RGB_MODULE_C4 = 12
    RGB_MODULE_ALL = 13


"""KTD2052 Series Classes"""


class KTD2052_RegMap:
    REG_ID = 0x00
    REG_MONITOR = 0x01
    REG_CONTROL = 0x02
    REG_IRED1 = 0x03
    REG_IGRN1 = 0x04
    REG_IBLU1 = 0x05
    REG_IRED2 = 0x06
    REG_IGRN2 = 0x07
    REG_IBLU2 = 0x08
    REG_IRED3 = 0x09
    REG_IGRN3 = 0x0A
    REG_IBLU3 = 0x0B
    REG_IRED4 = 0x0C
    REG_IGRN4 = 0x0D
    REG_IBLU4 = 0x0E
    REG_PG_CNTL = 0x0F
    REG_PG_FADE = 0x10
    REG_PG_RGB1 = 0x11
    REG_PG_RGB2 = 0x12
    REG_PG_RGB3 = 0x13
    REG_PG_RGB4 = 0x14
    REG_PG_WDT = 0x15  # Requires 2 writes


class KTD2052_RGBModuleSelect:
    RGB_MODULE_1 = 1
    RGB_MODULE_2 = 2
    RGB_MODULE_3 = 3
    RGB_MODULE_4 = 4
    RGB_MODULE_ALL = 5


class KTD2052_PatternGenModes:
    GENERATOR_OFF = 0b00
    GENERATE_4_PATTERNS = 0b01
    GENERATE_6_PATTERNS = 0b10
    GENERATE_8_PATTERNS = 0b11


class KTD2052_PatternTimeLen:
    DURATION_188MS = 0b000
    DURATION_250MS = 0b001
    DURATION_375MS = 0b010
    DURATION_500MS = 0b011
    DURATION_750MS = 0b100
    DURATION_1000MS = 0b101
    DURATION_1500MS = 0b110
    DURATION_2000MS = 0b111


"""General Classes for RGB LED Control and Color Representation"""


class EnableMode:
    MODE_GLOBAL_OFF = 0b00
    MODE_NIGHT = 0b01  # 0 - 1.5mA range
    MODE_DAY = 0b10  # 0 - 24mA range (Normal Mode)
    MODE_RESET_REGS = 0b11  # Reset all Registers to Default


class CoolExtend_Temp:
    DEGREES_135C = 0b00
    DEGREES_120C = 0b01
    DEGREES_105C = 0b10
    DEGREES_90C = 0b11


class FadeRate:
    RATE_31MS = 0b000
    RATE_63MS = 0b001
    RATE_125MS = 0b010
    RATE_250MS = 0b011
    RATE_500MS = 0b100
    RATE_1000MS = 0b101
    RATE_2000MS = 0b110
    RATE_4000MS = 0b111


class RGB_LED_Select:
    RED = 0
    GREEN = 1
    BLUE = 2
    MODULE = 3


class Common_Colors:
    BLACK = 0x000000
    WHITE = 0xFFFFFF
    RED = 0xFF0000
    GREEN = 0x00FF00
    BLUE = 0x0000FF
    YELLOW = 0xFFFF00
    CYAN = 0x00FFFF
    MAGENTA = 0xFF00FF
    SILVER = 0xC0C0C0
    GRAY = 0x808080
    MAROON = 0x800000
    OLIVE = 0x808000
    TEAL = 0x008080
    NAVY = 0x000080
    PURPLE = 0x800080
    ORANGE = 0xFFA500
    PINK = 0xFFC0CB
    LIME = 0x00FF00
    SKY_BLUE = 0x87CEEB
    DARK_RED = 0x8B0000
    DARK_GREEN = 0x006400
    DARK_BLUE = 0x00008B
    GOLD = 0xFFD700
    BEIGE = 0xF5F5DC
    BROWN = 0xA52A2A


"""
###################################################################################################
# Kinetic RGB Parent Class  #######################################################################
###################################################################################################
# Validation should be handled by all functions that call these
# Typically not for usage anywhere besides within Driver
"""


class Kinetic_RGB_Support:
    def __init__(self, i2cBus):
        self._i2cBus = i2cBus
        self._i2cPkt = bytearray(2)

    def _writeOneRegister(self, device, regAddr, value):
        self._i2cPkt[0] = regAddr
        self._i2cPkt[1] = value
        try:
            with device as i2cBus:
                i2cBus.write(self._i2cPkt)
        except OSError as e:
            raise OSError(f"I2C Write failed when writing to Reg 0x{regAddr:02X}: {e}")

    def _readOneRegister(self, device, regAddr):
        self._i2cPkt[0] = regAddr
        try:
            with device as i2cBus:
                i2cBus.write(self._i2cPkt, end=1)
                i2cBus.readinto(self._i2cPkt, end=1)
            return self._i2cPkt[0]
        except OSError as e:
            raise OSError(f"I2C Read failed when reading Reg 0x{regAddr:02X}: {e}")

    @staticmethod
    def _lookUpScaledSRGB(seriesNum, hexColorCode):
        if seriesNum == 2061:
            return (
                _KTD2061_SERIES_SRED_LST[(hexColorCode >> 16) & 0xFF],
                _KTD2061_SERIES_SGRN_LST[(hexColorCode >> 8) & 0xFF],
                _KTD2061_SERIES_SBLU_LST[(hexColorCode >> 0) & 0xFF],
            )
        if seriesNum == 2052:
            return (
                _KTD2052_SERIES_SRED_LST[(hexColorCode >> 16) & 0xFF],
                _KTD2052_SERIES_SGRN_LST[(hexColorCode >> 8) & 0xFF],
                _KTD2052_SERIES_SBLU_LST[(hexColorCode >> 0) & 0xFF],
            )
        raise ValueError("Unsupported Series. Only 2061 and 2052 are supported.")

    def _setColorOption(self, device, seriesNum, colorOption, hexColorCode, adjustColor):
        """Set Color for KTD2061 or KTD2052

        Assumes correct input aside from color option.
        Error checking should be done in inherited class methods,
            this is a private method that assumes valid input.

        Note: Handles both adjustment and non-adjustment of colors
                * pay attention to return in inherited methods.

        :returns: final color hex code.
        """
        if seriesNum == 2061:
            color_regs = {
                0: [KTD2061_RegMap.REG_IRED0, KTD2061_RegMap.REG_IGRN0, KTD2061_RegMap.REG_IBLU0],
                1: [KTD2061_RegMap.REG_IRED1, KTD2061_RegMap.REG_IGRN1, KTD2061_RegMap.REG_IBLU1],
            }
        elif seriesNum == 2052:
            color_regs = {
                1: [KTD2052_RegMap.REG_IRED1, KTD2052_RegMap.REG_IGRN1, KTD2052_RegMap.REG_IBLU1],
                2: [KTD2052_RegMap.REG_IRED2, KTD2052_RegMap.REG_IGRN2, KTD2052_RegMap.REG_IBLU2],
                3: [KTD2052_RegMap.REG_IRED3, KTD2052_RegMap.REG_IGRN3, KTD2052_RegMap.REG_IBLU3],
                4: [KTD2052_RegMap.REG_IRED4, KTD2052_RegMap.REG_IGRN4, KTD2052_RegMap.REG_IBLU4],
            }
        else:
            raise ValueError("Unsupported Series. Only 2061 and 2052 are supported.")

        if colorOption not in color_regs:
            raise ValueError(f"Invalid colorOption for KTD{seriesNum} Series")
        registerGroup = color_regs[colorOption]

        if adjustColor:
            red, grn, blu = self._lookUpScaledSRGB(seriesNum, hexColorCode)
        else:
            red = (hexColorCode >> 16) & 0xFF
            grn = (hexColorCode >> 8) & 0xFF
            blu = (hexColorCode >> 0) & 0xFF
        self._writeOneRegister(device, registerGroup[0], red)
        self._writeOneRegister(device, registerGroup[1], grn)
        self._writeOneRegister(device, registerGroup[2], blu)

        return (red << 16) | (grn << 8) | blu

    def _scaleColorLEDBrightness(  # noqa: PLR0917, PLR0913
        self, device, seriesNum, colorOption, scaledColorHexCode, ledSelect, newBrightnessPercent
    ):
        """
        Scale the brightness of the specified LEDs in an RGB module.

        Always takes the sRGB value of the color as input -> Consistent Visual Brightness
        Scales the LEDs of an RGB module individually for more control.

        Important: For current-controlled parts, the color tone WILL shift
        Note: Will clamp values scaled too high or too low to their respective values

        :returns: final color hex code after scale
        """
        if seriesNum == 2061:
            rMax = _KTD2061_SERIES_RMAX
            gMax = _KTD2061_SERIES_GMAX
            bMax = _KTD2061_SERIES_BMAX
            color_regs = {
                0: [KTD2061_RegMap.REG_IRED0, KTD2061_RegMap.REG_IGRN0, KTD2061_RegMap.REG_IBLU0],
                1: [KTD2061_RegMap.REG_IRED1, KTD2061_RegMap.REG_IGRN1, KTD2061_RegMap.REG_IBLU1],
            }
        elif seriesNum == 2052:
            rMax = _KTD2052_SERIES_RMAX
            gMax = _KTD2052_SERIES_GMAX
            bMax = _KTD2052_SERIES_BMAX
            color_regs = {
                1: [KTD2052_RegMap.REG_IRED1, KTD2052_RegMap.REG_IGRN1, KTD2052_RegMap.REG_IBLU1],
                2: [KTD2052_RegMap.REG_IRED2, KTD2052_RegMap.REG_IGRN2, KTD2052_RegMap.REG_IBLU2],
                3: [KTD2052_RegMap.REG_IRED3, KTD2052_RegMap.REG_IGRN3, KTD2052_RegMap.REG_IBLU3],
                4: [KTD2052_RegMap.REG_IRED4, KTD2052_RegMap.REG_IGRN4, KTD2052_RegMap.REG_IBLU4],
            }
        else:
            raise ValueError("Unsupported Series. Only 2061 and 2052 are supported.")

        if colorOption not in color_regs:
            raise ValueError(f"Invalid colorOption for KTD{seriesNum} Series")
        registerGroup = color_regs[colorOption]

        bright_scale = newBrightnessPercent / 100
        red = (scaledColorHexCode >> 16) & 0xFF
        grn = (scaledColorHexCode >> 8) & 0xFF
        blu = (scaledColorHexCode >> 0) & 0xFF
        scaledRed = min(
            round(red * bright_scale)
            if ledSelect in {RGB_LED_Select.MODULE, RGB_LED_Select.RED}
            else rMax
        )
        scaledGrn = min(
            round(grn * bright_scale)
            if ledSelect in {RGB_LED_Select.MODULE, RGB_LED_Select.GREEN}
            else gMax
        )
        scaledBlu = min(
            round(blu * bright_scale)
            if ledSelect in {RGB_LED_Select.MODULE, RGB_LED_Select.BLUE}
            else bMax
        )

        self._writeOneRegister(device, registerGroup[0], scaledRed)
        self._writeOneRegister(device, registerGroup[1], scaledGrn)
        self._writeOneRegister(device, registerGroup[2], scaledBlu)

        return (scaledRed << 16) | (scaledGrn << 8) | scaledBlu


"""
###################################################################################################
# KTD2061 Series Specific Class - inherits from Kinetic_RGB_Support ###############################
###################################################################################################
"""


class SERIES_KTD2061(Kinetic_RGB_Support):
    def __init__(self, i2cBus, slaveAddr=0x68):
        super().__init__(i2cBus)
        self._address = slaveAddr
        self._device = I2CDevice(self._i2cBus, slaveAddr)
        self._rgbModuleControlRegs = {
            KTD2061_RegMap.REG_ISELA12: 0x00,
            KTD2061_RegMap.REG_ISELA34: 0x00,
            KTD2061_RegMap.REG_ISELB12: 0x00,
            KTD2061_RegMap.REG_ISELB34: 0x00,
            KTD2061_RegMap.REG_ISELC12: 0x00,
            KTD2061_RegMap.REG_ISELC34: 0x00,
        }

        self._color0NoScale = 0x282828  # default Values in corresponding regs [0x03, 0x04, 0x05]
        self._color1NoScale = 0x606060  # default Values in corresponding regs [0x06, 0x07, 0x08]
        self._color0Scaled = None
        self._color1Scaled = None
        self._controlByte = 0

    def debug_print_all(self):
        for regAddr in range(0x02, 0x0F):
            print(f"Register 0x{regAddr:02X}: {bin(self._readOneRegister(self._device, regAddr))}")

    def check_device_status(self):
        """Check status of the device via register 0x00 and 0x01

        Please refer to page 9, 10, and 16 of the KTD2061 Series datasheet for more details.
        Reads and validates Register 0x00
            Bits  : Description
            [7:5] : Vendor ID
                        0b101 for Kinetic Technologies
            [4:0] : Die ID
                        0b00100 for KTD2061/60/59/58 Series
        Reads and parses Register 0x01
            Bits  : Description
            [7:4] : Die Revison
                        0001 = prototype
                        0010 = engineering samples
                        0011 = mass production *
            [3:3] : Short-Circuit Protection Status
                        0 = no LED_n output is shorted to ground *
                        1 = at least one LED_n output is shorted to ground
            [2:2] : BrightExtend™ Dropout Status
                        0 = there is no dropout, or BrightExtend™ is not enabled *
                        1 = there is dropout, and BrightExtend™ is enabled and active
            [1:1] : CoolExtend™ Die Temperature Status
                        0 = the die is not hot, and CoolExtend™ is not active *
                        1 = the die is hot, and CoolExtend™ is active
            [0:0] : VCC Under-Voltage Lockout or Over Temperature Shutdown Status
                        0 = VCC is above VUVLO, and the die is not in thermal shutdown *
                        1 = VCC is between VPOR and VUVLO, or the die is in thermal shutdown
            * indicates Expected Value

        :returns: (idReg, statusReg)
        """
        idReg = self._readOneRegister(self._device, KTD2061_RegMap.REG_ID)
        if ((idReg >> 5) == 0b101) and ((idReg & 0b11111) == 0b00100):
            print(f"Kinetic Technologies Vendor ID {(idReg >> 5):b} confirmed")
            print(f"KTD2061 Series Die ID {(idReg & 0b11111):05b} confirmed.")
        else:
            print("Warning: Vendor ID does not match Kinetic or Die Id does not match KTD2061")

        statusReg = self._readOneRegister(self._device, KTD2061_RegMap.REG_MONITOR)
        if (statusReg >> 4) == 0b0011 and statusReg & 0b1111 == 0:
            print(
                "Die Revision indicates mass production and no faults detected, "
                "device status is good."
            )
        else:
            print("One or more issues detected in device status:")
            print(f"Die Revision: {(statusReg >> 4):04b} (Expected 0011 for mass production)")
            print(
                f"Short-Circuit Protection Status: {(statusReg >> 3) & 0b1}"
                f" (Expected 0 for no shorts detected)"
            )
            print(
                f"BrightExtend™ Dropout Status: {(statusReg >> 2) & 0b1}"
                f" (Expected 0 for no dropout or BrightExtend™ not enabled)"
            )
            print(
                f"CoolExtend™ Die Temperature Status: {(statusReg >> 1) & 0b1}"
                f" (Expected 0 for die not hot or CoolExtend™ not active)"
            )
            print(
                f"VCC Under-Voltage Lockout or Over Temperature Shutdown Status: {statusReg & 0b1}"
                f" (Expected 0 for VCC above VUVLO and die not in thermal shutdown)"
            )

        return idReg, statusReg

    def global_control(self, enableMode=None, brightExtend=None, coolExtend=None, fadeRate=None):
        """Configure enable mode/brightExtend/coolExtend/fadeRate of all LEDS.

        Refer to page 9-10 of the KTD2061 Series datasheet for more details

        Recommended Quick Start settings is:    enableMode = EnableMode.MODE_Day
                                                brightExtend = 1
                                                coolExtend = CoolExtend_Temp.DEGREES_105C
                                                fadeRate = FadeRate.RATE_500MS

        If any of the below parameters are "None", it will use the current value/default

        :param enableMode:   see EnableMode for options, default is off
        :param brightExtend: 0 = Disabled, 1 = Enabled (default)
        :param coolExtend:   see CoolExtend_Temp for options, default is DEGREES_105C
        :param fadeRate:     see FadeRate for options, default is RATE_500MS
        """

        enableMode = (self._controlByte >> 6) & 0b011 if enableMode is None else enableMode
        brightExtend = (self._controlByte >> 5) & 0b001 if brightExtend is None else brightExtend
        coolExtend = (self._controlByte >> 3) & 0b011 if coolExtend is None else coolExtend
        fadeRate = (self._controlByte >> 0) & 0b111 if fadeRate is None else fadeRate

        for param, name, validRange in (
            (enableMode, "enableMode", 4),
            (brightExtend, "brightExtend", 2),
            (coolExtend, "coolExtend", 4),
            (fadeRate, "fadeRate", 8),
        ):
            if not isinstance(param, int):
                raise TypeError(f"{name} must be an int, got {type(param).__name__}")
            if param not in range(validRange):
                raise ValueError(
                    f"{name} must be a valid {(validRange - 1).bit_length()}-bit value"
                )

        if enableMode == EnableMode.MODE_RESET_REGS:
            self.global_reset_to_defaults()
        else:
            self._controlByte = (
                (enableMode << 6) | (brightExtend << 5) | (coolExtend << 3) | fadeRate
            )
            self._writeOneRegister(self._device, KTD2061_RegMap.REG_CONTROL, self._controlByte)

    def global_reset_to_defaults(self):
        """Reset all device registers to their default values."""

        self._writeOneRegister(
            self._device,
            KTD2061_RegMap.REG_CONTROL,
            (self._controlByte | (EnableMode.MODE_RESET_REGS << 6)),
        )
        self._controlByte = 0
        # default Values in corresponding regs [0x03, 0x04, 0x05] (RR, GG, BB)
        self._color0NoScale = 0x282828
        # default Values in corresponding regs [0x06, 0x07, 0x08] (RR, GG, BB)
        self._color1NoScale = 0x606060
        self._color0Scaled = None
        self._color1Scaled = None
        self._rgbModuleControlRegs = {
            KTD2061_RegMap.REG_ISELA12: 0x00,
            KTD2061_RegMap.REG_ISELA34: 0x00,
            KTD2061_RegMap.REG_ISELB12: 0x00,
            KTD2061_RegMap.REG_ISELB34: 0x00,
            KTD2061_RegMap.REG_ISELC12: 0x00,
            KTD2061_RegMap.REG_ISELC34: 0x00,
        }

    def set_color0(self, hexColorCode, adjustColor=True):
        """Set the color of RGBColorOption0 (R0, G0, B0)

        This can be used in tandem with set_color1 to create an array of colors.
        Supports both with and without adjusting for sRGB (visual)
            Please try out with and without adjusting for better understanding
        Refer page 11 and 17-18 of the KTD2061 Series datasheet for more details.

        :param hexColorCode: 24-bit hex color code in the format 0xRRGGBB
        :param adjustColor: adjusts the color values based on the SRGB lookup table if True
        """
        if not isinstance(hexColorCode, int):
            raise TypeError(f"hexColorCode must be an int, got {type(hexColorCode).__name__}")
        if hexColorCode < 0x000000 or hexColorCode > 0xFFFFFF:
            raise ValueError("hexColorCode must be a valid 24-bit hex color code")
        if not isinstance(adjustColor, bool):
            raise TypeError(f"adjustColor must be a bool, got {type(adjustColor).__name__}")

        newColor = self._setColorOption(self._device, 2061, 0, hexColorCode, adjustColor)
        self._color0NoScale = hexColorCode
        self._color0Scaled = None if not adjustColor else newColor

    def set_color1(self, hexColorCode, adjustColor=True):
        """Set the color of RGBColorOption1 (R1, G1, B1).

        This can be used in tandem with set_color0 to create an array of colors.
        Supports both with and without adjusting for sRGB (visual)
            Please try out with and without adjusting for better understanding
        Refer to page 11 and 17-18 of the KTD2061 Series datasheet for more details.

        :param hexColorCode: 24-bit hex color code in the format 0xRRGGBB
        :param adjustColor: adjusts the color values based on the SRGB lookup table if True
        """
        if not isinstance(hexColorCode, int):
            raise TypeError(f"hexColorCode must be an int, got {type(hexColorCode).__name__}")
        if hexColorCode < 0x000000 or hexColorCode > 0xFFFFFF:
            raise ValueError("hexColorCode must be a valid 24-bit hex color code")
        if not isinstance(adjustColor, bool):
            raise TypeError(f"adjustColor must be a bool, got {type(adjustColor).__name__}")

        newColor = self._setColorOption(self._device, 2061, 1, hexColorCode, adjustColor)
        self._color1NoScale = hexColorCode
        self._color1Scaled = None if not adjustColor else newColor

    def set_RGB_module_colorMix(
        self,
        rgbModuleNum=KTD2061_RGBModuleSelect.RGB_MODULE_ALL,
        redColorOption=0,
        grnColorOption=0,
        bluColorOption=0,
    ):
        """Set the color of any/all RGB Modules by mixing color0 and color1.

        Each RGB LED mix color0 and color1, allowing for 8 different colors across the modules.
        * For example, the combination of r1g0b1 can be selected.
        * If the colors are changed mid-pattern, fade0 will apply to reduce flicker.
        * Refer to page 11, 19-21 of the KTD2061 Series datasheet for more details.

        .. note:
            If RGB Modules are selectively enabled off, neither Day nor Night Mode will turn on
            those modules. By the same principle, if color0/color1 are set to 0x000000, then
            neither Day nor Night mode will turn on the modules using those.

        :param moduleNum: The selected RGB module, see KTD2061_RGBModuleSelect
        :param redColorOption: The red   RGBColorOption to output on the module (0 or 1)
        :param grnColorOption: The green RGBColorOption to output on the module (0 or 1)
        :param bluColorOption: The blue  RGBColorOption to output on the module (0 or 1)
        """

        if not isinstance(rgbModuleNum, int):
            raise TypeError(f"rgbModuleNum must be an int, got {type(rgbModuleNum).__name__}")
        if rgbModuleNum not in range(1, 14):
            raise ValueError("rgbModuleNum must be a valid selection.")

        for param, name, validRange in (
            (redColorOption, "redColorOption", 2),
            (grnColorOption, "grnColorOption", 2),
            (bluColorOption, "bluColorOption", 2),
        ):
            if not isinstance(param, int):
                raise TypeError(f"{name} must be an int, got {type(param).__name__}")
            if param not in range(validRange):
                raise ValueError(f"{name} must be either 0 or 1")

        if rgbModuleNum == KTD2061_RGBModuleSelect.RGB_MODULE_ALL:
            for regAddr in range(0x09, 0x0F):
                rgbConfigVal = (
                    (self._rgbModuleControlRegs[regAddr] & (0b10001000))
                    | ((redColorOption << 6) | (grnColorOption << 5) | (bluColorOption << 4))
                    | ((redColorOption << 2) | (grnColorOption << 1) | (bluColorOption << 0))
                )
                self._rgbModuleControlRegs[regAddr] = rgbConfigVal
                self._writeOneRegister(self._device, regAddr, rgbConfigVal)

        else:
            # each controls a pair of rgb modules
            regAddr = KTD2061_RegMap.REG_ISELA12 + ((rgbModuleNum - 1) // 2)
            if rgbModuleNum % 2 != 0:
                rgbConfigVal = (self._rgbModuleControlRegs[regAddr] & 0b10001111) | (
                    (redColorOption << 6) | (grnColorOption << 5) | (bluColorOption << 4)
                )
            else:
                rgbConfigVal = (self._rgbModuleControlRegs[regAddr] & 0b11111000) | (
                    (redColorOption << 2) | (grnColorOption << 1) | (bluColorOption << 0)
                )

            self._rgbModuleControlRegs[regAddr] = rgbConfigVal
            self._writeOneRegister(self._device, regAddr, rgbConfigVal)

    def set_color0_LED_brightness(self, ledSelect=RGB_LED_Select.MODULE, newBrightnessPercent=50):
        """Sets the brightness of color0 (R, G, B, All) according to the specified percentage.

        .. note:
            If the color was not scaled to sRGB when setting using set_color0, the brightness
            adjustment may not be as expected.

        Important: Due to the KTD2061 being current controlled, the color tone WILL shift

        :param ledSelect: The LED to adjust the brightness of, see RGB_LED_Select for options
        :param newBrightnessPercent: The new brightness level (0 - 200)
        """

        for param, name, validRange in (
            (ledSelect, "ledSelect", 4),
            (newBrightnessPercent, "newBrightness", 200),
        ):
            if not isinstance(param, int):
                raise TypeError(f"{name} must be an int, got {type(param).__name__}")
            if param not in range(validRange):
                raise ValueError(f"{name} must be a valid option")

        if self._color0Scaled is None:
            print(
                "Warning: Brightness may not adjust as expected since color is not scaled to sRGB"
            )

        colorHexCode = self._color0Scaled if self._color0Scaled is not None else self._color0NoScale
        self._color0Scaled = self._scaleColorLEDBrightness(
            self._device, 2061, 0, colorHexCode, ledSelect, newBrightnessPercent
        )

    def set_color1_LED_brightness(self, ledSelect=RGB_LED_Select.MODULE, newBrightnessPercent=50):
        """Sets the brightness of color1 (R, G, B, All) according to the specified percentage.

        Note:
            If the color was not scaled to sRGB when setting using set_color0, the brightness
            adjustment may not be as expected.

        Important: Due to the KTD2061 being current controlled, the color tone WILL shift

        :param ledSelect: The LED to adjust the brightness of, see RGB_LED_Select for options
        :param newBrightness: The new brightness level (0 - 200)
        """

        for param, name, validRange in (
            (ledSelect, "ledSelect", 4),
            (newBrightnessPercent, "newBrightness", 200),
        ):
            if not isinstance(param, int):
                raise TypeError(f"{name} must be an int, got {type(param).__name__}")
            if param not in range(validRange):
                raise ValueError(f"{name} must be a valid option")

        if self._color1Scaled is None:
            print(
                "Warning: Brightness may not adjust as expected since color is not scaled to sRGB"
            )

        colorHexCode = self._color1Scaled if self._color1Scaled is not None else self._color1NoScale
        self._color1Scaled = self._scaleColorLEDBrightness(
            self._device, 2061, 1, colorHexCode, ledSelect, newBrightnessPercent
        )

    def set_RGB_module_to_on(
        self, rgbModuleNum=KTD2061_RGBModuleSelect.RGB_MODULE_ALL, fadeRate=None
    ):
        """Fades on selected RGB module.

        .. note:
            If RGB Modules are selectively enabled off, neither Day nor Night Mode will turn on
            those modules. By the same principle, if color0/color1 are set to 0x000000, then
            neither Day nor Night mode will turn on the modules using those.

        :param rgbModuleNum: The RGB module to control, see KTD2061_RGBModuleSelect for options
        :param fadeRate: See FadeRate for options, default is None (use existing setting)
        """

        # Assign existing setting if desired
        fadeRate = (self._controlByte >> 0) & 0b111 if fadeRate is None else fadeRate

        if not isinstance(rgbModuleNum, int):
            raise TypeError(f"rgbModuleNum must be an int, got {type(rgbModuleNum).__name__}")
        if rgbModuleNum not in range(1, 14):
            raise ValueError("rgbModuleNum must be a valid selection.")
        if not isinstance(fadeRate, int):
            raise TypeError(f"fadeRate must be an int or None, got {type(fadeRate).__name__}")
        if fadeRate not in range(8):
            raise ValueError("fadeRate must be a valid selection.")

        # Can omit this line if no change; for predictibility, however, it is included
        self.global_control(fadeRate=fadeRate)
        if rgbModuleNum == KTD2061_RGBModuleSelect.RGB_MODULE_ALL:
            for selRegAddr in range(0x09, 0x0F):
                rgbConfigVal = self._rgbModuleControlRegs[selRegAddr] | 0b10001000
                self._rgbModuleControlRegs[selRegAddr] = rgbConfigVal
                self._writeOneRegister(self._device, selRegAddr, rgbConfigVal)
        else:
            regAddr = KTD2061_RegMap.REG_ISELA12 + ((rgbModuleNum - 1) // 2)
            if rgbModuleNum % 2 != 0:
                rgbConfigVal = self._rgbModuleControlRegs[regAddr] | 0b10000000
            else:
                rgbConfigVal = self._rgbModuleControlRegs[regAddr] | 0b00001000

            self._rgbModuleControlRegs[regAddr] = rgbConfigVal
            self._writeOneRegister(self._device, regAddr, rgbConfigVal)

    def set_RGB_module_to_off(
        self, rgbModuleNum=KTD2061_RGBModuleSelect.RGB_MODULE_ALL, fadeRate=None
    ):
        """Fades off selected RGB module.

        .. note:
            If RGB Modules are selectively enabled off, neither Day nor Night Mode will turn on
            those modules. By the same principle, if color0/color1 are set to 0x000000, then
            neither Day nor Night mode will turn on the modules using those.

        :param rgbModuleNum:  The RGB module to control, see KTD2061_RGBModuleSelect for options
        :param fadeRate: See FadeRate for options, default is None (use existing setting)
        """

        # Assign existing setting if desired
        fadeRate = (self._controlByte >> 0) & 0b111 if fadeRate is None else fadeRate

        if not isinstance(rgbModuleNum, int):
            raise TypeError(f"rgbModuleNum must be an int, got {type(rgbModuleNum).__name__}")
        if rgbModuleNum not in range(1, 14):
            raise ValueError("rgbModuleNum must be a valid selection.")
        if not isinstance(fadeRate, int):
            raise TypeError(f"fadeRate must be an int or None, got {type(fadeRate).__name__}")
        if fadeRate not in range(8):
            raise ValueError("fadeRate must be a valid selection.")

        # Can omit this line if no change; for predictibility, however, it is included
        self.global_control(fadeRate=fadeRate)
        if rgbModuleNum == KTD2061_RGBModuleSelect.RGB_MODULE_ALL:
            for selRegAddr in range(0x09, 0x0F):
                rgbConfigVal = self._rgbModuleControlRegs[selRegAddr] & ~(0b10001000)
                self._rgbModuleControlRegs[selRegAddr] = rgbConfigVal
                self._writeOneRegister(self._device, selRegAddr, rgbConfigVal)
        else:
            regAddr = KTD2061_RegMap.REG_ISELA12 + ((rgbModuleNum - 1) // 2)
            if rgbModuleNum % 2 != 0:
                rgbConfigVal = self._rgbModuleControlRegs[regAddr] & ~(0b10000000)
            else:
                rgbConfigVal = self._rgbModuleControlRegs[regAddr] & ~(0b00001000)

            self._rgbModuleControlRegs[regAddr] = rgbConfigVal
            self._writeOneRegister(self._device, regAddr, rgbConfigVal)


"""
###################################################################################################
# KTD2052 Series Specific Class - inherits from Kinetic_RGB_Support ###############################
###################################################################################################
"""


class SERIES_KTD2052(Kinetic_RGB_Support):
    def __init__(self, i2cBus, slaveAddr=0x74, AutoBreathe=False):
        super().__init__(i2cBus)
        self._address = slaveAddr
        self._device = I2CDevice(self._i2cBus, slaveAddr)
        self._autobreathe = AutoBreathe
        self._controlByte = 0b00000000 if AutoBreathe else 0b10111100
        # R = 0x03, 0x06, 0x09, 0x0C
        # G = 0x04, 0x07, 0x0A, 0x0D
        # B = 0x05, 0x08, 0x0B, 0x0E
        # default Values in corresponding regs (RR, GG, BB)
        # The default for KTD2052A/C is 0x000000. For KTD2052B/D, it is 0x000040
        self._color1NoScale = 0x000000 if AutoBreathe else 0x000040
        self._color2NoScale = 0x000000 if AutoBreathe else 0x000040
        self._color3NoScale = 0x000000 if AutoBreathe else 0x000040
        self._color4NoScale = 0x000000 if AutoBreathe else 0x000040
        self._color1Scaled = None
        self._color2Scaled = None
        self._color3Scaled = None
        self._color4Scaled = None
        self._patternGenControlByte = 0b00000000 if AutoBreathe else 0b11011111
        self._rgbPatternGenConfigRegs = (
            {
                KTD2052_RegMap.REG_PG_FADE: 0x00,
                KTD2052_RegMap.REG_PG_RGB1: 0x00,
                KTD2052_RegMap.REG_PG_RGB2: 0x00,
                KTD2052_RegMap.REG_PG_RGB3: 0x00,
                KTD2052_RegMap.REG_PG_RGB4: 0x00,
            }
            if AutoBreathe
            else {
                KTD2052_RegMap.REG_PG_FADE: 0x07,
                KTD2052_RegMap.REG_PG_RGB1: 0x07,
                KTD2052_RegMap.REG_PG_RGB2: 0x07,
                KTD2052_RegMap.REG_PG_RGB3: 0x07,
                KTD2052_RegMap.REG_PG_RGB4: 0x07,
            }
        )
        self._patternCycles = 0b01000000 if AutoBreathe else 0x00

    def debug_print_all(self):
        for regAddr in range(0x02, 0x15):
            print(f"Register 0x{regAddr:02X}: {bin(self._readOneRegister(self._device, regAddr))}")

    def check_device_status(self):
        """Check status of the device via register 0x00 and 0x01

        Please refer to page 9, 10, and 16 of the KTD2052 Series datasheet for more details.
        Reads and validates Register 0x00
            Bits  : Description
            [7:5] : Vendor ID
                        0b101 for Kinetic Technologies
            [4:0] : Die ID
                        0b00110 for KTD2052A/C
                        0b00111 for KTD2052B/D
            Reads and parses Register 0x01
            Bits  : Description
            [7:4] : Reserved
            [3:3] : Short-Circuit Protection Status
                        0 = no LED_n output is shorted to ground *
                        1 = at least one LED_n output is shorted to ground
            [2:2] : BrightExtend™ Dropout Status
                        0 = there is no dropout, or BrightExtend™ is not enabled *
                        1 = there is dropout, and BrightExtend™ is enabled and active
            [1:1] : CoolExtend™ Die Temperature Status
                        0 = the die is not hot, and CoolExtend™ is not active *
                        1 = the die is hot, and CoolExtend™ is active
            [0:0] : VCC Under-Voltage Lockout or Over Temperature Shutdown Status
                        0 = VCC is above VUVLO, and the die is not in thermal shutdown *
                        1 = VCC is between VPOR and VUVLO, or the die is in thermal shutdown
            * indicates Expected Value
        :returns: (idReg, statusReg)
        """
        idReg = self._readOneRegister(self._device, KTD2052_RegMap.REG_ID)
        if (idReg >> 5) == 0b101:
            print(f"Kinetic Technologies Vendor ID {(idReg >> 5):b} confirmed")
        else:
            print("Warning: Vendor ID does not match Kinetic Technologies")
        if (idReg & 0b11111) == 0b00110:
            print(f"KTD2052A/C Series Die ID {(idReg & 0b11111):05b} confirmed.")
        elif (idReg & 0b11111) == 0b00111:
            print(f"KTD2052B/D Series Die ID {(idReg & 0b11111):05b} confirmed.")
        else:
            print("Warning: Die Id does not match any KTD2052 series part")

        statusReg = self._readOneRegister(self._device, KTD2052_RegMap.REG_MONITOR)
        if statusReg & 0b1111 == 0:
            print("No faults detected, device status is good.")
        else:
            print("One or more issues detected in device status:")
            print(
                f"Short-Circuit Protection Status: {(statusReg >> 3) & 0b1}"
                f" (Expected 0 for no shorts detected)"
            )
            print(
                f"BrightExtend™ Dropout Status: {(statusReg >> 2) & 0b1}"
                f" (Expected 0 for no dropout or BrightExtend™ not enabled)"
            )
            print(
                f"CoolExtend™ Die Temperature Status: {(statusReg >> 1) & 0b1}"
                f" (Expected 0 for die not hot or CoolExtend™ not active)"
            )
            print(
                f"VCC Under-Voltage Lockout or Over Temperature Shutdown Status: {statusReg & 0b1}"
                f" (Expected 0 for VCC above VUVLO and die not in thermal shutdown)"
            )

        return idReg, statusReg

    def global_control(self, enableMode=None, brightExtend=None, coolExtend=None, fadeRate=None):
        """Configure enable mode/brightExtend/coolExtend/fadeRate of all LEDS

        Refer to page 9-10 of the KTD2052 Series datasheet for more details

        Recommended Quick Start settings is:    enableMode = EnableMode.MODE_Day
                                                brightExtend = 1
                                                coolExtend = CoolExtend_Temp.DEGREES_105C
                                                fadeRate = FadeRate.RATE_500MS

        If any of the below parameters are "None", it will use the current value/default

        :param enableMode:   see EnableMode for options, controls on/off of all RGB LED Modules
        :param brightExtend: 0 = Disabled, 1 = Enabled
        :param coolExtend:   see CoolExtend_Temp for options
        :param fadeRate:     sets FadeRate0, see FadeRate for options
        """

        enableMode = (self._controlByte >> 6) & 0b011 if enableMode is None else enableMode
        brightExtend = (self._controlByte >> 5) & 0b001 if brightExtend is None else brightExtend
        coolExtend = (self._controlByte >> 3) & 0b011 if coolExtend is None else coolExtend
        fadeRate = (self._controlByte >> 0) & 0b111 if fadeRate is None else fadeRate

        for param, name, validRange in (
            (enableMode, "enableMode", 4),
            (brightExtend, "brightExtend", 2),
            (coolExtend, "coolExtend", 4),
            (fadeRate, "fadeRate", 8),
        ):
            if not isinstance(param, int):
                raise TypeError(f"{name} must be an int, got {type(param).__name__}")
            if param not in range(validRange):
                raise ValueError(
                    f"{name} must be a valid {(validRange - 1).bit_length()}-bit value"
                )

        if enableMode == EnableMode.MODE_RESET_REGS:
            self.global_reset_to_defaults()
        else:
            self._controlByte = (
                (enableMode << 6) | (brightExtend << 5) | (coolExtend << 3) | fadeRate
            )
            self._writeOneRegister(self._device, KTD2052_RegMap.REG_CONTROL, self._controlByte)

    def global_reset_to_defaults(self):
        """Resets all device registers to their default values."""
        self._writeOneRegister(
            self._device,
            KTD2052_RegMap.REG_CONTROL,
            ((self._controlByte & 0b00111111) | (EnableMode.MODE_RESET_REGS << 6)),
        )
        self._controlByte = 0b00000000 if self._autobreathe else 0b10111100
        # R = 0x03, 0x06, 0x09, 0x0C
        # G = 0x04, 0x07, 0x0A, 0x0D
        # B = 0x05, 0x08, 0x0B, 0x0E
        # default Values in corresponding regs (RR, GG, BB)
        # The default for KTD2052A/C is 0x000000. For KTD2052B/D, it is 0x000040
        self._color1NoScale = 0x000000 if self._autobreathe else 0x000040
        self._color2NoScale = 0x000000 if self._autobreathe else 0x000040
        self._color3NoScale = 0x000000 if self._autobreathe else 0x000040
        self._color4NoScale = 0x000000 if self._autobreathe else 0x000040
        self._color1Scaled = None
        self._color2Scaled = None
        self._color3Scaled = None
        self._color4Scaled = None
        self._patternGenControlByte = 0b00000000 if self._autobreathe else 0b11011111
        self._rgbPatternGenConfigRegs = (
            {
                KTD2052_RegMap.REG_PG_FADE: 0x00,
                KTD2052_RegMap.REG_PG_RGB1: 0x00,
                KTD2052_RegMap.REG_PG_RGB2: 0x00,
                KTD2052_RegMap.REG_PG_RGB3: 0x00,
                KTD2052_RegMap.REG_PG_RGB4: 0x00,
            }
            if self._autobreathe
            else {
                KTD2052_RegMap.REG_PG_FADE: 0x07,
                KTD2052_RegMap.REG_PG_RGB1: 0x07,
                KTD2052_RegMap.REG_PG_RGB2: 0x07,
                KTD2052_RegMap.REG_PG_RGB3: 0x07,
                KTD2052_RegMap.REG_PG_RGB4: 0x07,
            }
        )
        self._patternCycles = 0b01000000 if self._autobreathe else 0x00

    def set_RGBX_color(
        self, hexColorCode, rgbModule=KTD2052_RGBModuleSelect.RGB_MODULE_ALL, adjustColor=True
    ):
        """Sets the color of the specified RGB LED module

        Supports both with and without adjusting for sRGB (visual)
            Please try out with and without adjusting for better understanding

        Refer page 11 and 17-18 of the KTD2052 Series datasheet for more details.

        :param hexColorCode: 24-bit hex color code in the format 0xRRGGBB
        :param rgbModule: RGB module to adjust the brightness of, see KTD2052_RGBModuleSelect
        :param adjustColor: adjusts the color values based on the SRGB lookup table if True
        """

        if not isinstance(hexColorCode, int):
            raise TypeError(f"hexColorCode must be an int, got {type(hexColorCode).__name__}")
        if hexColorCode < 0x000000 or hexColorCode > 0xFFFFFF:
            raise ValueError("hexColorCode must be a valid 24-bit hex color code")
        if not isinstance(rgbModule, int):
            raise TypeError(f"rgbModule must be an int, got {type(rgbModule).__name__}")
        if rgbModule not in range(1, 6):
            raise ValueError(
                "rgbModule must be a valid RGB module select value. See KTD2052_RGBModuleSelect"
            )
        if not isinstance(adjustColor, bool):
            raise TypeError(f"adjustColor must be a bool, got {type(adjustColor).__name__}")

        if rgbModule == KTD2052_RGBModuleSelect.RGB_MODULE_ALL:
            modules = [1, 2, 3, 4]
        else:
            modules = [rgbModule]

        for rgb in modules:
            newColor = self._setColorOption(self._device, 2052, rgb, hexColorCode, adjustColor)

            # equivalent of self._colorXNoScale = hexColorCode
            setattr(self, f"_color{rgb}NoScale", hexColorCode)
            setattr(self, f"_color{rgb}Scaled", None if not adjustColor else newColor)

    def set_colorX_LED_brightness(
        self,
        ledSelect=RGB_LED_Select.MODULE,
        rgbModule=KTD2052_RGBModuleSelect.RGB_MODULE_ALL,
        newBrightnessPercent=50,
    ):
        """Sets the brightness of color0 (R, G, B, All) according to the specified percentage.

        .. note:
            If the color was not scaled to sRGB when setting using set_color0, the brightness
            adjustment may not be as expected.

        Important: Due to the KTD2052 being current controlled, the color tone WILL shift

        :param ledSelect: LED to adjust the brightness of, see RGB_LED_Select
        :param rgbModule: RGB module to adjust the brightness of, see KTD2052_RGBModuleSelect
        :param newBrightnessPercent: new brightness level (0 - 200)
        """
        for param, name, validRange in (
            (ledSelect, "ledSelect", 4),
            (newBrightnessPercent, "newBrightness", 200),
        ):
            if not isinstance(param, int):
                raise TypeError(f"{name} must be an int, got {type(param).__name__}")
            if param not in range(validRange):
                raise ValueError(f"{name} must be a valid option")

        if rgbModule == KTD2052_RGBModuleSelect.RGB_MODULE_ALL:
            modules = [1, 2, 3, 4]
        else:
            modules = [rgbModule]

        for rgb in modules:
            if getattr(self, f"_color{rgb}Scaled") is None:
                print(
                    f"Warning: Brightness may not adjust as expected since color of RGB module"
                    f" {rgb} is not scaled to sRGB"
                )

            colorScaled = getattr(self, f"_color{rgb}Scaled")
            colorHexCode = (
                colorScaled if colorScaled is not None else getattr(self, f"_color{rgb}NoScale")
            )
            setattr(
                self,
                f"_color{rgb}Scaled",
                self._scaleColorLEDBrightness(
                    self._device, 2052, rgb, colorHexCode, ledSelect, newBrightnessPercent
                ),
            )

    def pattern_gen_control(
        self, patternGenMode=None, patternDuration=None, patternGenFadeRate=None
    ):
        """Configure the pattern generator (mode/pattern duration/fade rate1)

        Refer to page 11 of the KTD2052 Series datasheet for more details

        Recommended Quick Start settings is:
            * patternGenMode = KTD2052_PatternGenModes.GENERATE_4_PATTERNS
            * patternDuration = KTD2052_PatternTimeLen.DURATION_500MS
            * patternGenFadeRate = FadeRate.RATE_500MS
        Or refer to page 15 of the KTD2052 Series datasheet as the defaults depend on AutoBreathe

        If any of the below parameters are "None", it will use the current value/default
        :param patternGenMode:  sets the amount of patterns to repeat
        :param patternDuration:  sets the duration of each pattern slot
        :param patternGenFadeRate: sets FadeRate1 (toggleable with FadeRate0). See FadeRate
        """

        patternGenMode = (
            (self._patternGenControlByte >> 6) & 0b011 if patternGenMode is None else patternGenMode
        )
        patternDuration = (
            (self._patternGenControlByte >> 3) & 0b111
            if patternDuration is None
            else patternDuration
        )
        patternGenFadeRate = (
            (self._patternGenControlByte >> 0) & 0b111
            if patternGenFadeRate is None
            else patternGenFadeRate
        )

        for param, name, validRange in (
            (patternGenMode, "patternGenMode", 4),
            (patternDuration, "patternDuration", 8),
            (patternGenFadeRate, "patternGenFadeRate", 8),
        ):
            if not isinstance(param, int):
                raise TypeError(f"{name} must be an int, got {type(param).__name__}")
            if param not in range(validRange):
                raise ValueError(
                    f"{name} must be a valid {(validRange - 1).bit_length()}-bit value"
                )

        self._patternGenControlByte = (
            (patternGenMode << 6) | (patternDuration << 3) | patternGenFadeRate
        )
        self._writeOneRegister(
            self._device, KTD2052_RegMap.REG_PG_CNTL, self._patternGenControlByte
        )

    def pattern_slot_fade_selection(self, fadeOption):
        """Select the fade option for each pattern slot.

        Select either the global fade rate (0x02[2:0]) or the pattern gen fade rate (0x0F[2:0])
        Each bit position corresponds with the fadeOption for the pattern slot.
            7 = FadeRate0 (global fade rate) or FadeRate1 (pattern gen fade rate) for slot 7
            6 = FadeRate0 (global fade rate) or FadeRate1 (pattern gen fade rate) for slot 6
            .
            .
            .
            1 = FadeRate0 (global fade rate) or FadeRate1 (pattern gen fade rate) for slot 1
            0 = FadeRate0 (global fade rate) or FadeRate1 (pattern gen fade rate) for slot 0

        :param fadeOption: 8 bit value, use 0bXXXXXXXX notation for readability
        """
        if not isinstance(fadeOption, int):
            raise TypeError(f"fadeOption must be an int, got {type(fadeOption).__name__}")
        if fadeOption < 0 or fadeOption > 255:
            raise ValueError(f"fadeOption must be a valid 8-bit value")

        self._rgbPatternGenConfigRegs[KTD2052_RegMap.REG_PG_FADE] = fadeOption
        self._writeOneRegister(self._device, KTD2052_RegMap.REG_PG_FADE, fadeOption)

    def pattern_configuration_slot(
        self, patternSlot=0, rgb1On=True, rgb2On=False, rgb3On=False, rgb4On=False
    ):
        """Configure RGB Modules for the Pattern Generator by Slot

        The KTD2052 series contains a pattern generator with 8 max individual patterns.
        Each RGB channel can be independently controlled, fading on or off, per pattern slot.
        This functions controls the patterns by slot.
            See pattern_configuration_rgb to control by rgb

        Use pattern_slot_fade_selection in tandem to configure the fade rates used per pattern

        :param patternSlot: The slot number (0-7)
        :param rgb1On: On Status for RGB1 (True or False), default is True  (on)
        :param rgb2On: On Status for RGB2 (True or False), default is False (off)
        :param rgb3On: On Status for RGB3 (True or False), default is False (off)
        :param rgb4On: On Status for RGB4 (True or False), default is False (off)
        """

        if not isinstance(patternSlot, int):
            raise TypeError(f"patternSlot must be an int, got {type(patternSlot).__name__}")
        if patternSlot < 0 or patternSlot > 7:
            raise ValueError(f"patternSlot must be a valid 3-bit value")
        for param, name in (
            (rgb1On, "rgb1On"),
            (rgb2On, "rgb2On"),
            (rgb3On, "rgb3On"),
            (rgb4On, "rgb4On"),
        ):
            if not isinstance(param, bool):
                raise TypeError(f"{name} must be a boolean value, got {type(param).__name__}")

        rgb1PatternConfig = (
            self._rgbPatternGenConfigRegs[KTD2052_RegMap.REG_PG_RGB1] & ~(1 << patternSlot)
        ) | (rgb1On << patternSlot)
        rgb2PatternConfig = (
            self._rgbPatternGenConfigRegs[KTD2052_RegMap.REG_PG_RGB2] & ~(1 << patternSlot)
        ) | (rgb2On << patternSlot)
        rgb3PatternConfig = (
            self._rgbPatternGenConfigRegs[KTD2052_RegMap.REG_PG_RGB3] & ~(1 << patternSlot)
        ) | (rgb3On << patternSlot)
        rgb4PatternConfig = (
            self._rgbPatternGenConfigRegs[KTD2052_RegMap.REG_PG_RGB4] & ~(1 << patternSlot)
        ) | (rgb4On << patternSlot)

        self._writeOneRegister(self._device, KTD2052_RegMap.REG_PG_RGB1, rgb1PatternConfig)
        self._writeOneRegister(self._device, KTD2052_RegMap.REG_PG_RGB2, rgb2PatternConfig)
        self._writeOneRegister(self._device, KTD2052_RegMap.REG_PG_RGB3, rgb3PatternConfig)
        self._writeOneRegister(self._device, KTD2052_RegMap.REG_PG_RGB4, rgb4PatternConfig)
        self._rgbPatternGenConfigRegs[KTD2052_RegMap.REG_PG_RGB1] = rgb1PatternConfig
        self._rgbPatternGenConfigRegs[KTD2052_RegMap.REG_PG_RGB2] = rgb2PatternConfig
        self._rgbPatternGenConfigRegs[KTD2052_RegMap.REG_PG_RGB3] = rgb3PatternConfig
        self._rgbPatternGenConfigRegs[KTD2052_RegMap.REG_PG_RGB4] = rgb4PatternConfig

    def pattern_configuration_rgb(
        self, rgbModule=KTD2052_RGBModuleSelect.RGB_MODULE_ALL, patternConfig=0b00000000
    ):
        """Configure RGB Modules for the Pattern Generator by RGB

        The KTD2052 series comes with a pattern generator that supports 8 configurable patterns.
        Each RGB module can be independently controlled, fading on or off, per pattern slot.

        This functions controls the patterns by rgb.
        See pattern_configuration_slot to control by pattern slot
        Use pattern_slot_fade_selection to control the fade selection of each pattern slot

        :param rgbModule: The RGB channel number (1-4), see KTD2052_RGBModuleSelect
        :param patternConfig: 8 bit pattern config, 1 = RGB ON. Use 0bXXXXXXXX
        """

        if not isinstance(rgbModule, int):
            raise TypeError(f"rgbModule must be an int, got {type(rgbModule).__name__}")
        if rgbModule not in range(1, 6):
            raise ValueError(
                "rgbModule must be a valid RGB module select value. See KTD2052_RGBModuleSelect"
            )
        if not isinstance(patternConfig, int):
            raise TypeError(f"patternConfig must be a int, got {type(patternConfig).__name__}")
        if patternConfig < 0 or patternConfig > 255:
            raise ValueError("patternConfig must be a valid 8 bit integer")

        if rgbModule == KTD2052_RGBModuleSelect.RGB_MODULE_ALL:
            for rgbModuleRegAddr in range(
                KTD2052_RegMap.REG_PG_RGB1, KTD2052_RegMap.REG_PG_RGB4 + 1
            ):
                self._writeOneRegister(self._device, rgbModuleRegAddr, patternConfig)
                self._rgbPatternGenConfigRegs[rgbModuleRegAddr] = patternConfig
        else:
            rgbModuleRegAddr = KTD2052_RegMap.REG_PG_RGB1 + (rgbModule - 1)
            self._writeOneRegister(self._device, rgbModuleRegAddr, patternConfig)
            self._rgbPatternGenConfigRegs[rgbModuleRegAddr] = patternConfig

    def pattern_cycles_WDT_config(self, cycles):
        """
        Sets the repeating pattern cycles using the Watchdog Timer (WDT).

        cycles =       0: Timeout, patterns done.
        0 < cycles < 255: Number of cycles, counting down.
        cycles =     255: Infinitely repeating pattern.

        Note: must write twice to internally transfer & i2c acknowledge.
        :param cycles: Number of cycles for the WDT pattern. 255 cycles = infinitly repeating
        """

        if not isinstance(cycles, int):
            raise TypeError(f"cycles must be an int, got {type(cycles).__name__}")
        if cycles < 0 or cycles > 255:
            raise ValueError("Max 254 Cycles, with 255 indicating infinite repetition")
        self._writeOneRegister(self._device, KTD2052_RegMap.REG_PG_WDT, cycles)
        self._writeOneRegister(self._device, KTD2052_RegMap.REG_PG_WDT, cycles)

    def check_pattern_cycles_remaining(self):
        """
        Checks the remaining cycles for the Watchdog Timer (WDT) pattern.

        :returns: Number of remaining cycles
            cycles =       0: Timeout, patterns done.
            0 < cycles < 255: Number of cycles, counting down.
            cycles =     255: Infinitely repeating pattern.
        """

        cycles = self._readOneRegister(self._device, KTD2052_RegMap.REG_PG_WDT)
        if cycles == 0:
            self._controlByte &= 0b00111111
            self._controlByte |= EnableMode.MODE_GLOBAL_OFF << 6
            print("Watchdog Timer pattern has timed out.")
        elif cycles < 255:
            print(f"{cycles} cycles remaining for Watchdog Timer pattern.")
        else:
            print("Watchdog Timer pattern is infinitely repeating with no countdown.")

        return cycles


"""
###################################################################################################
# Kinetic RGB Product Classes #####################################################################
###################################################################################################
"""
# KTD2061 Series Products
KTD2061 = lambda i2cBus: SERIES_KTD2061(i2cBus, slaveAddr=0x68)
KTD2060 = lambda i2cBus: SERIES_KTD2061(i2cBus, slaveAddr=0x6B)
KTD2059 = lambda i2cBus: SERIES_KTD2061(i2cBus, slaveAddr=0x6A)
KTD2058 = lambda i2cBus: SERIES_KTD2061(i2cBus, slaveAddr=0x69)

# KTD2052 Series Products
KTD2052A = lambda i2cBus: SERIES_KTD2052(i2cBus, slaveAddr=0x74, AutoBreathe=False)
KTD2052B = lambda i2cBus: SERIES_KTD2052(i2cBus, slaveAddr=0x74, AutoBreathe=True)
KTD2052C = lambda i2cBus: SERIES_KTD2052(i2cBus, slaveAddr=0x75, AutoBreathe=False)
KTD2052D = lambda i2cBus: SERIES_KTD2052(i2cBus, slaveAddr=0x75, AutoBreathe=True)

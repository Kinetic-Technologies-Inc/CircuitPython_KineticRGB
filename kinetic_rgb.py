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
* Kinetic Technologies `KTD2061 RGB LED Driver <https://www.kinet-ic.com/ktd2061/>`_
    * Also support KTD2061 variants (KTD2058, KTD2059, KTD2060)
* Kinetic Technologies `KTD2052A RGB LED Driver <https://www.kinet-ic.com/ktd2052/>`_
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
__repo__ = "https://github.com/Kinetic-Technologies-Inc/CircuitPython_KineticRGB.git"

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
    "CoolExtendTemp",
    "RGBSelectLed",
    "FadeRate",
    "CommonColors",
    "KTD2052RegMap",
    "KTD2052RGBModuleSelect",
    "KTD2052PatternGenModes",
    "KTD2052PatternTimeLen",
    "KTD2061RegMap",
    "KTD2061RGBModuleSelect",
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


class KTD2061RegMap:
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


class KTD2061RGBModuleSelect:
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


class KTD2052RegMap:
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


class KTD2052RGBModuleSelect:
    RGB_MODULE_1 = 1
    RGB_MODULE_2 = 2
    RGB_MODULE_3 = 3
    RGB_MODULE_4 = 4
    RGB_MODULE_ALL = 5


class KTD2052PatternGenModes:
    GENERATOR_OFF = 0b00
    GENERATE_4_PATTERNS = 0b01
    GENERATE_6_PATTERNS = 0b10
    GENERATE_8_PATTERNS = 0b11


class KTD2052PatternTimeLen:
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


class CoolExtendTemp:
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


class RGBSelectLed:
    RED = 0
    GREEN = 1
    BLUE = 2
    MODULE = 3


class CommonColors:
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


class KineticRGBSupport:
    def __init__(self, i2c_bus, i2c_slave_address):
        self._device = I2CDevice(i2c_bus, i2c_slave_address)
        self._i2c_pkt = bytearray(2)

    def _write_one_register(self, reg_addr, value):
        self._i2c_pkt[0] = reg_addr
        self._i2c_pkt[1] = value
        try:
            with self._device as i2c_bus:
                i2c_bus.write(self._i2c_pkt)
        except OSError as e:
            raise OSError(f"I2C Write failed when writing to Reg 0x{reg_addr:02X}: {e}") from e

    def _read_one_register(self, reg_addr):
        self._i2c_pkt[0] = reg_addr
        try:
            with self._device as i2c_bus:
                i2c_bus.write(self._i2c_pkt, end=1)
                i2c_bus.readinto(self._i2c_pkt, end=1)
            return self._i2c_pkt[0]
        except OSError as e:
            raise OSError(f"I2C Read failed when reading Reg 0x{reg_addr:02X}: {e}") from e

    @staticmethod
    def _lookup_scaled_srgb(series_num, hex_color_code):
        if series_num == 2061:
            return (
                _KTD2061_SERIES_SRED_LST[(hex_color_code >> 16) & 0xFF],
                _KTD2061_SERIES_SGRN_LST[(hex_color_code >> 8) & 0xFF],
                _KTD2061_SERIES_SBLU_LST[(hex_color_code >> 0) & 0xFF],
            )
        if series_num == 2052:
            return (
                _KTD2052_SERIES_SRED_LST[(hex_color_code >> 16) & 0xFF],
                _KTD2052_SERIES_SGRN_LST[(hex_color_code >> 8) & 0xFF],
                _KTD2052_SERIES_SBLU_LST[(hex_color_code >> 0) & 0xFF],
            )
        raise ValueError("Unsupported Series. Only 2061 and 2052 are supported.")

    def _set_color(self, series_num, color_option, hex_color_code, adjust_color):
        """Set Color for KTD2061 or KTD2052

        Assumes correct input aside from color option.
        Error checking should be done in inherited class methods,
            this is a private method that assumes valid input.

        Note: Handles both adjustment and non-adjustment of colors
                * pay attention to return in inherited methods.

        :returns: final color hex code.
        """
        if series_num == 2061:
            color_regs = {
                0: [KTD2061RegMap.REG_IRED0, KTD2061RegMap.REG_IGRN0, KTD2061RegMap.REG_IBLU0],
                1: [KTD2061RegMap.REG_IRED1, KTD2061RegMap.REG_IGRN1, KTD2061RegMap.REG_IBLU1],
            }
        elif series_num == 2052:
            color_regs = {
                1: [KTD2052RegMap.REG_IRED1, KTD2052RegMap.REG_IGRN1, KTD2052RegMap.REG_IBLU1],
                2: [KTD2052RegMap.REG_IRED2, KTD2052RegMap.REG_IGRN2, KTD2052RegMap.REG_IBLU2],
                3: [KTD2052RegMap.REG_IRED3, KTD2052RegMap.REG_IGRN3, KTD2052RegMap.REG_IBLU3],
                4: [KTD2052RegMap.REG_IRED4, KTD2052RegMap.REG_IGRN4, KTD2052RegMap.REG_IBLU4],
            }
        else:
            raise ValueError("Unsupported Series. Only 2061 and 2052 are supported.")

        if color_option not in color_regs:
            raise ValueError(f"Invalid colorOption for KTD{series_num} Series")
        register_group = color_regs[color_option]

        if adjust_color:
            red, grn, blu = self._lookup_scaled_srgb(series_num, hex_color_code)
        else:
            red = (hex_color_code >> 16) & 0xFF
            grn = (hex_color_code >> 8) & 0xFF
            blu = (hex_color_code >> 0) & 0xFF
        self._write_one_register(register_group[0], red)
        self._write_one_register(register_group[1], grn)
        self._write_one_register(register_group[2], blu)

        return (red << 16) | (grn << 8) | blu

    def _scale_rgb_led_brightness(  # noqa: PLR0917, PLR0913
        self, series_num, color_option, scaled_color_hex, led_sel, brightness_percent
    ):
        """Scale the brightness of the specified LEDs in an RGB module.

        Always takes the sRGB value of the color as input -> Consistent Visual Brightness
        Scales the LEDs of an RGB module individually for more control.

        Important: For current-controlled parts, the color tone WILL shift
        Note: Will clamp values scaled too high or too low to their respective values

        :returns: final color hex code after scale
        """
        if series_num == 2061:
            r_max = _KTD2061_SERIES_RMAX
            grn_max = _KTD2061_SERIES_GMAX
            blu_max = _KTD2061_SERIES_BMAX
            color_regs = {
                0: [KTD2061RegMap.REG_IRED0, KTD2061RegMap.REG_IGRN0, KTD2061RegMap.REG_IBLU0],
                1: [KTD2061RegMap.REG_IRED1, KTD2061RegMap.REG_IGRN1, KTD2061RegMap.REG_IBLU1],
            }
        elif series_num == 2052:
            r_max = _KTD2052_SERIES_RMAX
            grn_max = _KTD2052_SERIES_GMAX
            blu_max = _KTD2052_SERIES_BMAX
            color_regs = {
                1: [KTD2052RegMap.REG_IRED1, KTD2052RegMap.REG_IGRN1, KTD2052RegMap.REG_IBLU1],
                2: [KTD2052RegMap.REG_IRED2, KTD2052RegMap.REG_IGRN2, KTD2052RegMap.REG_IBLU2],
                3: [KTD2052RegMap.REG_IRED3, KTD2052RegMap.REG_IGRN3, KTD2052RegMap.REG_IBLU3],
                4: [KTD2052RegMap.REG_IRED4, KTD2052RegMap.REG_IGRN4, KTD2052RegMap.REG_IBLU4],
            }
        else:
            raise ValueError("Unsupported Series. Only 2061 and 2052 are supported.")

        if color_option not in color_regs:
            raise ValueError(f"Invalid colorOption for KTD{series_num} Series")
        register_group = color_regs[color_option]

        bright_scale = brightness_percent / 100
        red = (scaled_color_hex >> 16) & 0xFF
        grn = (scaled_color_hex >> 8) & 0xFF
        blu = (scaled_color_hex >> 0) & 0xFF
        scaled_red = (
            min(round(red * bright_scale), r_max)
            if led_sel in {RGBSelectLed.MODULE, RGBSelectLed.RED}
            else red
        )
        scaled_grn = (
            min(round(grn * bright_scale), grn_max)
            if led_sel in {RGBSelectLed.MODULE, RGBSelectLed.GREEN}
            else grn
        )
        scaled_blu = (
            min(round(blu * bright_scale), blu_max)
            if led_sel in {RGBSelectLed.MODULE, RGBSelectLed.BLUE}
            else blu
        )

        self._write_one_register(register_group[0], scaled_red)
        self._write_one_register(register_group[1], scaled_grn)
        self._write_one_register(register_group[2], scaled_blu)

        return (scaled_red << 16) | (scaled_grn << 8) | scaled_blu


"""
###################################################################################################
# KTD2061 Series Specific Class - inherits from Kinetic_RGB_Support ###############################
###################################################################################################
"""


class SeriesKTD2061(KineticRGBSupport):
    def __init__(self, i2c_bus, slave_addr=0x68):
        super().__init__(i2c_bus, slave_addr)
        self._address = slave_addr
        self._rgb_module_control_regs = {
            KTD2061RegMap.REG_ISELA12: 0x00,
            KTD2061RegMap.REG_ISELA34: 0x00,
            KTD2061RegMap.REG_ISELB12: 0x00,
            KTD2061RegMap.REG_ISELB34: 0x00,
            KTD2061RegMap.REG_ISELC12: 0x00,
            KTD2061RegMap.REG_ISELC34: 0x00,
        }

        self._color0_no_scale = 0x282828  # default Values in corresponding regs [0x03, 0x04, 0x05]
        self._color1_no_scale = 0x606060  # default Values in corresponding regs [0x06, 0x07, 0x08]
        self._color0_scaled = None
        self._color1_scaled = None
        self._control_byte = 0

    def debug_print_all(self) -> None:
        for reg_addr in range(0x02, 0x0F):
            print(f"Register 0x{reg_addr:02X}: {bin(self._read_one_register(reg_addr))}")

    def check_device_status(self) -> tuple[int, int]:
        """Check status of the device via register 0x00 and 0x01

        **Register 0x00**

        * **[7:5]** Vendor ID
            * ``0b101``: Kinetic Technologies
        * **[4:0]** Die ID
            * ``0b00100``: KTD2061/60/59/58 Series

        **Register 0x01**

        * **[7:4]** Die Revison
            * ``0b0001``: prototype
            * ``0b0010``: engineering samples
            * ``0b0011``: mass production *(expected)*
        * **[3:3]** Short-Circuit Protection Status
            * ``0b0``: No LED_n output is shorted to ground *(expected)*
            * ``0b1``: At least one LED_n output is shorted to ground
        * **[2:2]** BrightExtend™ Dropout Status
            * ``0b0``: No dropout, or BrightExtend™ is not enabled *(expected)*
            * ``0b1``: Dropout, and BrightExtend™ is enabled and active
        * **[1:1]** CoolExtend™ Die Temperature Status
            * ``0b0``: Die is not hot, and CoolExtend™ is not active *(expected)*
            * ``0b1``: Die is hot, and CoolExtend™ is active
        * **[0:0]** VCC Under-Voltage Lockout or Over Temperature Shutdown Status
            * ``0b0``: VCC is above VUVLO, and the die is not in thermal shutdown *(expected)*
            * ``0b1``: VCC is between VPOR and VUVLO, or the die is in thermal shutdown

        .. seealso::

            Page 9, 10, and 16 of the KTD2061 Series datasheet for more details.

        :returns: Tuple of ``(id_reg, status_reg)`` values
        """
        id_reg = self._read_one_register(KTD2061RegMap.REG_ID)
        if ((id_reg >> 5) == 0b101) and ((id_reg & 0b11111) == 0b00100):
            print(f"Kinetic Technologies Vendor ID {(id_reg >> 5):b} confirmed")
            print(f"KTD2061 Series Die ID {(id_reg & 0b11111):05b} confirmed.")
        else:
            print("Warning: Vendor ID does not match Kinetic or Die Id does not match KTD2061")

        status_reg = self._read_one_register(KTD2061RegMap.REG_MONITOR)
        if (status_reg >> 4) == 0b0011 and status_reg & 0b1111 == 0:
            print(
                "Die Revision indicates mass production and no faults detected, "
                "device status is good."
            )
        else:
            die_rev = (status_reg >> 4) & 0b1111
            sc_status = (status_reg >> 3) & 0b1
            be_dropout = (status_reg >> 2) & 0b1
            ce_active = (status_reg >> 1) & 0b1
            vcc_under = status_reg & 0b1

            print("One or more issues detected in device status:")
            print(f"Die Revision: {die_rev:04b} (Expected 0011 for mass production)")
            print(
                f"Short-Circuit Protection Status: {sc_status} (Expected 0 for no shorts detected)"
            )
            print(
                f"BrightExtend™ Dropout Status: {be_dropout}"
                " (Expected 0 for no dropout or BrightExtend™ not enabled)"
            )
            print(
                f"CoolExtend™ Die Temperature Status: {ce_active}"
                " (Expected 0 for die not hot or CoolExtend™ not active)"
            )
            print(
                f"VCC Under-Voltage Lockout or Over Temperature Shutdown Status: {vcc_under}"
                " (Expected 0 for VCC above VUVLO and die not in thermal shutdown)"
            )

        return id_reg, status_reg

    def global_control(
        self,
        enable_mode: int | None = None,
        bright_ext: int | None = None,
        cool_ext: int | None = None,
        fade_rate0: int | None = None,
    ) -> None:
        """Configure enable mode/brightExtend/coolExtend/fadeRate0 of all LEDS.

        Recommended Quick Start settings is:
        .. code-block:: python

            enable_mode = EnableMode.MODE_Day
            bright_extend = 1
            cool_extend = CoolExtendTemp.DEGREES_105C
            fade_rate0 = FadeRate.RATE_500MS

        .. seealso::

            Pages 9 & 10 of the KTD2061 Series datasheet for more details.

        .. note::

            If the rgb modules are not enabled on, Day/Night mode will not turn them on.

        If any of the below parameters are ``None`` (or omitted), it will use the
        existing values so that the register value is preserved

        :param enable_mode: see EnableMode for options (0-3)
        :param bright_ext:  0 = Disabled, 1 = Enabled
        :param cool_ext:    see CoolExtendTemp for options (0-3)
        :param fade_rate0:  see FadeRate for options (0-7)
        :raises TypeError: If any parameter is not of the correct type (int | None)
        :raises ValueError: If any parameter is not within the valid range
        """

        enable_mode = (self._control_byte >> 6) & 0b011 if enable_mode is None else enable_mode
        bright_ext = (self._control_byte >> 5) & 0b001 if bright_ext is None else bright_ext
        cool_ext = (self._control_byte >> 3) & 0b011 if cool_ext is None else cool_ext
        fade_rate0 = (self._control_byte >> 0) & 0b111 if fade_rate0 is None else fade_rate0

        for param, name, valid_range in (
            (enable_mode, "enable_mode", 4),
            (bright_ext, "bright_extend", 2),
            (cool_ext, "cool_extend", 4),
            (fade_rate0, "fade_rate0", 8),
        ):
            if not isinstance(param, int):
                raise TypeError(f"{name} must be an int, got {type(param).__name__}")
            if param not in range(valid_range):
                raise ValueError(
                    f"{name} must be a valid {(valid_range - 1).bit_length()}-bit value"
                )

        if enable_mode == EnableMode.MODE_RESET_REGS:
            self.global_reset_to_defaults()
        else:
            self._control_byte = (
                (enable_mode << 6) | (bright_ext << 5) | (cool_ext << 3) | fade_rate0
            )
            self._write_one_register(KTD2061RegMap.REG_CONTROL, self._control_byte)

    def global_reset_to_defaults(self) -> None:
        """Reset all device registers to their default values."""

        self._control_byte |= EnableMode.MODE_RESET_REGS << 6
        self._write_one_register(KTD2061RegMap.REG_CONTROL, self._control_byte)
        self._control_byte = 0
        # default Values in corresponding regs [0x03, 0x04, 0x05] (RR, GG, BB)
        self._color0_no_scale = 0x282828
        # default Values in corresponding regs [0x06, 0x07, 0x08] (RR, GG, BB)
        self._color1_no_scale = 0x606060
        self._color0_scaled = None
        self._color1_scaled = None
        self._rgb_module_control_regs = {
            KTD2061RegMap.REG_ISELA12: 0x00,
            KTD2061RegMap.REG_ISELA34: 0x00,
            KTD2061RegMap.REG_ISELB12: 0x00,
            KTD2061RegMap.REG_ISELB34: 0x00,
            KTD2061RegMap.REG_ISELC12: 0x00,
            KTD2061RegMap.REG_ISELC34: 0x00,
        }

    def set_color0(self, hex_color_code: int, adjust_color: bool = True) -> None:
        """Set the color of RGBColorOption0 (R0, G0, B0)

        This can be used in tandem with set_color1 to create an array of colors.
        Supports both with and without adjusting for sRGB (visual). Testing both is recommended.

        .. seealso::

            Page 11 and 17-18 of the KTD2061 Series datasheet for more details.

        .. note::

            If color0 is set to 0x000000, then selectively enabling the rgb module will not turn
            it on.

            Fade0 will apply to reduce flicker if the colors are changed mid-pattern.

        :param hex_color_code: 24-bit hex color code in the format 0xRRGGBB
        :param adjust_color: if True, adjusts color code for sRGB (visual)
        :raise TypeError: If any parameter is not of the correct type (int or bool)
        :raise ValueError: If any parameter is not within the valid range
        """
        if not isinstance(hex_color_code, int):
            raise TypeError(f"hex_color_code must be an int, got {type(hex_color_code).__name__}")
        if hex_color_code < 0x000000 or hex_color_code > 0xFFFFFF:
            raise ValueError("hex_color_code must be a valid 24-bit hex color code")
        if not isinstance(adjust_color, bool):
            raise TypeError(f"adjustColor must be a bool, got {type(adjust_color).__name__}")

        new_color = self._set_color(2061, 0, hex_color_code, adjust_color)
        self._color0_no_scale = hex_color_code
        self._color0_scaled = None if not adjust_color else new_color

    def set_color1(self, hex_color_code: int, adjust_color: bool = True) -> None:
        """Set the color of RGBColorOption1 (R1, G1, B1).

        This can be used in tandem with set_color0 to create an array of colors.
        Supports both with and without adjusting for sRGB (visual). Testing both is recommended.

        .. seealso::

            Page 11 and 17-18 of the KTD2061 Series datasheet for more details.

        .. note::

            If color1 is set to 0x000000, then selectively enabling the rgb module will not turn
            it on.

            Fade0 will apply to reduce flicker if the colors are changed mid-pattern.

        :param hex_color_code: 24-bit hex color code in the format 0xRRGGBB
        :param adjust_color: if True, adjusts color code for sRGB (visual)
        :raise TypeError: If any parameter is not of the correct type (int or bool)
        :raise ValueError: If any parameter is not within the valid range
        """

        if not isinstance(hex_color_code, int):
            raise TypeError(f"hex_color_code must be an int, got {type(hex_color_code).__name__}")
        if hex_color_code < 0x000000 or hex_color_code > 0xFFFFFF:
            raise ValueError("hex_color_code must be a valid 24-bit hex color code")
        if not isinstance(adjust_color, bool):
            raise TypeError(f"adjust_color must be a bool, got {type(adjust_color).__name__}")

        new_color = self._set_color(2061, 1, hex_color_code, adjust_color)
        self._color1_no_scale = hex_color_code
        self._color1_scaled = None if not adjust_color else new_color

    def set_rgb_module_color_mix(
        self,
        rgb_module: int = KTD2061RGBModuleSelect.RGB_MODULE_ALL,
        red_option: int = 0,
        grn_option: int = 0,
        blu_option: int = 0,
    ) -> None:
        """Set the color of any/all RGB Modules by mixing color0 and color1.

        Each RGB LED mix color0 and color1, allowing for 8 different colors across the modules.
            * i.e. The combination of r1g0b1 can be selected.

        .. seealso::

            Page 11, 19-21 of the KTD2061 Series datasheet for more details.

        .. note::

            Setting the color mix does not turn on the module. If either color0 or color1 are set
            to 0x000000, then even selectively enabling the rgb module will not turn it on.

            Fade0 will apply to reduce flicker if the colors are changed mid-pattern.

        :param rgb_module: The selected RGB module, see KTD2061_RGBModuleSelect
        :param red_option: The red   RGBColorOption to output on the module (0 or 1)
        :param grn_option: The green RGBColorOption to output on the module (0 or 1)
        :param blu_option: The blue  RGBColorOption to output on the module (0 or 1)
        :raise TypeError: If any parameter is not of the correct type (int)
        :raise ValueError: If any parameter is not within the valid range
        """

        if not isinstance(rgb_module, int):
            raise TypeError(f"rgb_module must be an int, got {type(rgb_module).__name__}")
        if rgb_module not in range(1, 14):
            raise ValueError("rgb_module must be a valid selection.")

        for param, name, valid_range in (
            (red_option, "red_option", 2),
            (grn_option, "grn_option", 2),
            (blu_option, "blu_option", 2),
        ):
            if not isinstance(param, int):
                raise TypeError(f"{name} must be an int, got {type(param).__name__}")
            if param not in range(valid_range):
                raise ValueError(f"{name} must be either 0 or 1")

        if rgb_module == KTD2061RGBModuleSelect.RGB_MODULE_ALL:
            for reg_addr in range(0x09, 0x0F):
                rgb_color_mix = (
                    (self._rgb_module_control_regs[reg_addr] & (0b10001000))
                    | ((red_option << 6) | (grn_option << 5) | (blu_option << 4))
                    | ((red_option << 2) | (grn_option << 1) | (blu_option << 0))
                )
                self._rgb_module_control_regs[reg_addr] = rgb_color_mix
                self._write_one_register(reg_addr, rgb_color_mix)

        else:
            # each controls a pair of rgb modules
            reg_addr = KTD2061RegMap.REG_ISELA12 + ((rgb_module - 1) // 2)
            if rgb_module % 2 != 0:
                rgb_color_mix = (self._rgb_module_control_regs[reg_addr] & 0b10001111) | (
                    (red_option << 6) | (grn_option << 5) | (blu_option << 4)
                )
            else:
                rgb_color_mix = (self._rgb_module_control_regs[reg_addr] & 0b11111000) | (
                    (red_option << 2) | (grn_option << 1) | (blu_option << 0)
                )

            self._rgb_module_control_regs[reg_addr] = rgb_color_mix
            self._write_one_register(reg_addr, rgb_color_mix)

    def set_color0_led_brightness(
        self, led_sel: int = RGBSelectLed.MODULE, brightness_percent: int = 50
    ) -> None:
        """Sets the brightness of color0 (R, G, B, All) according to the specified percentage.

        **Important**:
            Due to the KTD2061 being current controlled, the color tone WILL shift when adjusting
            brightness.

        .. note::

            If the color was not scaled to sRGB when setting using set_color0, the brightness
            adjustment may not be as expected. Also, the brightness can be adjusted even if the
            rgb module is not enabled.

        :param led_sel: The LED to adjust the brightness of, see RGB_LED_Select for options
        :param brightness_percent: The new brightness level (0 - 200)
        :raise TypeError: If any parameter is not of the correct type (int)
        :raise ValueError: If any parameter is not within the valid range
        """

        for param, name, valid_range in (
            (led_sel, "led_sel", 4),
            (brightness_percent, "brightness_percent", 200),
        ):
            if not isinstance(param, int):
                raise TypeError(f"{name} must be an int, got {type(param).__name__}")
            if param not in range(valid_range):
                raise ValueError(f"{name} must be a valid option")

        if self._color0_scaled is None:
            print(
                "Warning: Color is not scaled to sRGB,brightness adjustment may not be as expected"
            )

        color_hex_code = (
            self._color0_scaled if self._color0_scaled is not None else self._color0_no_scale
        )
        self._color0_scaled = self._scale_rgb_led_brightness(
            2061, 0, color_hex_code, led_sel, brightness_percent
        )

    def set_color1_led_brightness(
        self, led_sel: int = RGBSelectLed.MODULE, brightness_percent: int = 50
    ) -> None:
        """Sets the brightness of color1 (R, G, B, All) according to the specified percentage.

        **Important**:
            Due to the KTD2061 being current controlled, the color tone WILL shift when adjusting
            brightness.

        .. note::

            If the color was not scaled to sRGB when setting using set_color0, the brightness
            adjustment may not be as expected. Also, the brightness can be adjusted even if the
            rgb module is not enabled.

        :param led_sel: The LED to adjust the brightness of, see RGB_LED_Select for options
        :param brightness_percent: The new brightness level (0 - 200)
        :raise TypeError: If any parameter is not of the correct type (int)
        :raise ValueError: If any parameter is not within the valid range
        """

        for param, name, valid_range in (
            (led_sel, "ledSelect", 4),
            (brightness_percent, "newBrightness", 200),
        ):
            if not isinstance(param, int):
                raise TypeError(f"{name} must be an int, got {type(param).__name__}")
            if param not in range(valid_range):
                raise ValueError(f"{name} must be a valid option")

        if self._color1_scaled is None:
            print(
                "Warning: Color is not scaled to sRGB,brightness adjustment may not be as expected"
            )

        color_hex_code = (
            self._color1_scaled if self._color1_scaled is not None else self._color1_no_scale
        )
        self._color1_scaled = self._scale_rgb_led_brightness(
            2061, 1, color_hex_code, led_sel, brightness_percent
        )

    def set_rgb_module_to_on(
        self, rgb_module: int = KTD2061RGBModuleSelect.RGB_MODULE_ALL, fade_rate: int | None = None
    ) -> None:
        """Fades on selected RGB module.

        .. note::

            If Day/Night Mode is not enabled, enabling the rgb module(s) will not turn them on.
            Additionally, if color0/color1 are set to 0x000000, the rgb modules will not turn
            on even if Day/Night mode is enabled.

        :param rgb_module: The RGB module to control, see KTD2061_RGBModuleSelect for options
        :param fade_rate: See FadeRate for options, default is None (use existing setting)
        :raise TypeError: If any parameter is not of the correct type (int, None)
        :raise ValueError: If any parameter is not within the valid range
        """

        # Assign existing setting if desired (from global control register)
        fade_rate = (self._control_byte >> 0) & 0b111 if fade_rate is None else fade_rate

        if not isinstance(rgb_module, int):
            raise TypeError(f"rgb_module must be an int, got {type(rgb_module).__name__}")
        if rgb_module not in range(1, 14):
            raise ValueError("rgb_module must be a valid selection.")
        if not isinstance(fade_rate, int):
            raise TypeError(f"fade_rate must be an int or None, got {type(fade_rate).__name__}")
        if fade_rate not in range(8):
            raise ValueError("fade_rate must be a valid selection.")

        # Can omit this line if no change; for predictibility, however, it is included
        self.global_control(fade_rate0=fade_rate)
        if rgb_module == KTD2061RGBModuleSelect.RGB_MODULE_ALL:
            for sel_reg_addr in range(0x09, 0x0F):
                rgb_config = self._rgb_module_control_regs[sel_reg_addr] | 0b10001000
                self._rgb_module_control_regs[sel_reg_addr] = rgb_config
                self._write_one_register(sel_reg_addr, rgb_config)
        else:
            reg_addr = KTD2061RegMap.REG_ISELA12 + ((rgb_module - 1) // 2)
            if rgb_module % 2 != 0:
                rgb_config = self._rgb_module_control_regs[reg_addr] | 0b10000000
            else:
                rgb_config = self._rgb_module_control_regs[reg_addr] | 0b00001000

            self._rgb_module_control_regs[reg_addr] = rgb_config
            self._write_one_register(reg_addr, rgb_config)

    def set_rgb_module_to_off(
        self, rgb_module: int = KTD2061RGBModuleSelect.RGB_MODULE_ALL, fade_rate: int | None = None
    ) -> None:
        """Fades off selected RGB module.

        .. note::

            Day/Night Mode will not affect the fade off of selected RGB modules.

        :param rgb_module: The RGB module to control, see KTD2061_RGBModuleSelect for options
        :param fade_rate: See FadeRate for options, default is None (use existing setting)
        :raise TypeError: If any parameter is not of the correct type (int, None)
        :raise ValueError: If any parameter is not within the valid range
        """

        # Assign existing setting if desired (from global control register)
        fade_rate = (self._control_byte >> 0) & 0b111 if fade_rate is None else fade_rate

        if not isinstance(rgb_module, int):
            raise TypeError(f"rgb_module must be an int, got {type(rgb_module).__name__}")
        if rgb_module not in range(1, 14):
            raise ValueError("rgb_module must be a valid selection.")
        if not isinstance(fade_rate, int):
            raise TypeError(f"fade_rate must be an int or None, got {type(fade_rate).__name__}")
        if fade_rate not in range(8):
            raise ValueError("fade_rate must be a valid selection.")

        # Can omit this line if no change; for predictibility, however, it is included
        self.global_control(fade_rate0=fade_rate)
        if rgb_module == KTD2061RGBModuleSelect.RGB_MODULE_ALL:
            for sel_reg_addr in range(0x09, 0x0F):
                rgb_config = self._rgb_module_control_regs[sel_reg_addr] & ~(0b10001000)
                self._rgb_module_control_regs[sel_reg_addr] = rgb_config
                self._write_one_register(sel_reg_addr, rgb_config)
        else:
            reg_addr = KTD2061RegMap.REG_ISELA12 + ((rgb_module - 1) // 2)
            if rgb_module % 2 != 0:
                rgb_config = self._rgb_module_control_regs[reg_addr] & ~(0b10000000)
            else:
                rgb_config = self._rgb_module_control_regs[reg_addr] & ~(0b00001000)

            self._rgb_module_control_regs[reg_addr] = rgb_config
            self._write_one_register(reg_addr, rgb_config)


"""

###################################################################################################
# KTD2052 Series Specific Class - inherits from Kinetic_RGB_Support ###############################
###################################################################################################
"""


class SeriesKTD2052(KineticRGBSupport):
    def __init__(self, i2c_bus, slave_addr=0x74, autobreathe=False):
        super().__init__(i2c_bus, slave_addr)
        self._address = slave_addr
        self._autobreathe = autobreathe
        self._control_byte = 0b00000000 if autobreathe else 0b10111100
        # R = 0x03, 0x06, 0x09, 0x0C
        # G = 0x04, 0x07, 0x0A, 0x0D
        # B = 0x05, 0x08, 0x0B, 0x0E
        # default Values in corresponding regs (RR, GG, BB)
        # The default for KTD2052A/C is 0x000000. For KTD2052B/D, it is 0x000040
        self._color1_no_scale = 0x000000 if autobreathe else 0x000040
        self._color2_no_scale = 0x000000 if autobreathe else 0x000040
        self._color3_no_scale = 0x000000 if autobreathe else 0x000040
        self._color4_no_scale = 0x000000 if autobreathe else 0x000040
        self._color1_scaled = None
        self._color2_scaled = None
        self._color3_scaled = None
        self._color4_scaled = None
        self._patterngen_control_byte = 0b00000000 if autobreathe else 0b11011111
        self._patterngen_rgb_config_regs = (
            {
                KTD2052RegMap.REG_PG_FADE: 0x00,
                KTD2052RegMap.REG_PG_RGB1: 0x00,
                KTD2052RegMap.REG_PG_RGB2: 0x00,
                KTD2052RegMap.REG_PG_RGB3: 0x00,
                KTD2052RegMap.REG_PG_RGB4: 0x00,
            }
            if autobreathe
            else {
                KTD2052RegMap.REG_PG_FADE: 0x07,
                KTD2052RegMap.REG_PG_RGB1: 0x07,
                KTD2052RegMap.REG_PG_RGB2: 0x07,
                KTD2052RegMap.REG_PG_RGB3: 0x07,
                KTD2052RegMap.REG_PG_RGB4: 0x07,
            }
        )
        self._patternCycles = 0b01000000 if autobreathe else 0x00

    def debug_print_all(self) -> None:
        for reg_addr in range(0x02, 0x15):
            print(f"Register 0x{reg_addr:02X}: {bin(self._read_one_register(reg_addr))}")

    def check_device_status(self) -> None:
        """Check status of the device via register 0x00 and 0x01

        **Register 0x00**

        * **[7:5]** Vendor ID
            * ``0b101``: Kinetic Technologies
        * **[4:0]** Die ID
            * ``0b00110`` for KTD2052A/C
            * ``0b00111`` for KTD2052B/D

        **Register 0x01**

        * **[7:4]** Reserved
        * **[3:3]** Short-Circuit Protection Status
            * ``0b0``: No LED_n output is shorted to ground *(expected)*
            * ``0b1``: At least one LED_n output is shorted to ground
        * **[2:2]** BrightExtend™ Dropout Status
            * ``0b0``: No dropout, or BrightExtend™ is not enabled *(expected)*
            * ``0b1``: Dropout, and BrightExtend™ is enabled and active
        * **[1:1]** CoolExtend™ Die Temperature Status
            * ``0b0``: Die is not hot, and CoolExtend™ is not active *(expected)*
            * ``0b1``: Die is hot, and CoolExtend™ is active
        * **[0:0]** VCC Under-Voltage Lockout or Over Temperature Shutdown Status
            * ``0b0``: VCC is above VUVLO, and the die is not in thermal shutdown *(expected)*
            * ``0b1``: VCC is between VPOR and VUVLO, or the die is in thermal shutdown

        .. seealso::

            Page 9, 10, and 16 of the KTD2052 Series datasheet for more details.


        :returns: Tuple of ``(id_reg, status_reg)`` values
        """
        id_reg = self._read_one_register(KTD2052RegMap.REG_ID)
        if (id_reg >> 5) == 0b101:
            print(f"Kinetic Technologies Vendor ID {(id_reg >> 5):b} confirmed")
        else:
            print("Warning: Vendor ID does not match Kinetic Technologies")
        if (id_reg & 0b11111) == 0b00110:
            print(f"KTD2052A/C Series Die ID {(id_reg & 0b11111):05b} confirmed.")
        elif (id_reg & 0b11111) == 0b00111:
            print(f"KTD2052B/D Series Die ID {(id_reg & 0b11111):05b} confirmed.")
        else:
            print("Warning: Die Id does not match any KTD2052 series part")

        status_reg = self._read_one_register(KTD2052RegMap.REG_MONITOR)
        if status_reg & 0b1111 == 0:
            print("No faults detected, device status is good.")
        else:
            sc_status = (status_reg >> 3) & 0b1
            be_dropout = (status_reg >> 2) & 0b1
            ce_active = (status_reg >> 1) & 0b1
            vcc_under = status_reg & 0b1

            print("One or more issues detected in device status:")
            print(
                f"Short-Circuit Protection Status: {sc_status} (Expected 0 for no shorts detected)"
            )
            print(
                f"BrightExtend™ Dropout Status: {be_dropout}"
                " (Expected 0 for no dropout or BrightExtend™ not enabled)"
            )
            print(
                f"CoolExtend™ Die Temperature Status: {ce_active}"
                " (Expected 0 for die not hot or CoolExtend™ not active)"
            )
            print(
                f"VCC Under-Voltage Lockout or Over Temperature Shutdown Status: {vcc_under}"
                " (Expected 0 for VCC above VUVLO and die not in thermal shutdown)"
            )

        return id_reg, status_reg

    def global_control(
        self,
        enable_mode: int | None = None,
        bright_ext: int | None = None,
        cool_ext: int | None = None,
        fade_rate0: int | None = None,
    ) -> None:
        """Configure enable mode/brightExtend/coolExtend/fadeRate0 of all LEDS

        Recommended Quick Start settings is:
        .. code-block:: python

            enable_mode = EnableMode.MODE_Day
            bright_extend = 1
            cool_extend = CoolExtendTemp.DEGREES_105C
            fade_rate0 = FadeRate.RATE_500MS

        .. seealso::

            Pages 9 & 10 of the KTD2061 Series datasheet for more details.

        .. note::

            If colorX is set to 0x000000, Day/Night mode will not turn that rgb module on.

        If any of the below parameters are ``None`` (or omitted), it will use the
        existing values so that the register value is preserved

        :param enable_mode: see EnableMode for options
        :param bright_ext:  0 = Disabled, 1 = Enabled
        :param cool_ext:    see CoolExtendTemp for options
        :param fade_rate0:  sets FadeRate0, see FadeRate for options
        :raises TypeError: If any parameter is not of the correct type (int | None)
        :raises ValueError: If any parameter is not within the valid range
        """

        enable_mode = (self._control_byte >> 6) & 0b011 if enable_mode is None else enable_mode
        bright_ext = (self._control_byte >> 5) & 0b001 if bright_ext is None else bright_ext
        cool_ext = (self._control_byte >> 3) & 0b011 if cool_ext is None else cool_ext
        fade_rate0 = (self._control_byte >> 0) & 0b111 if fade_rate0 is None else fade_rate0

        for param, name, valid_range in (
            (enable_mode, "enable_mode", 4),
            (bright_ext, "bright_ext", 2),
            (cool_ext, "cool_ext", 4),
            (fade_rate0, "fade_rate0", 8),
        ):
            if not isinstance(param, int):
                raise TypeError(f"{name} must be an int, got {type(param).__name__}")
            if param not in range(valid_range):
                raise ValueError(
                    f"{name} must be a valid {(valid_range - 1).bit_length()}-bit value"
                )

        if enable_mode == EnableMode.MODE_RESET_REGS:
            self.global_reset_to_defaults()
        else:
            self._control_byte = (
                (enable_mode << 6) | (bright_ext << 5) | (cool_ext << 3) | fade_rate0
            )
            self._write_one_register(KTD2052RegMap.REG_CONTROL, self._control_byte)

    def global_reset_to_defaults(self) -> None:
        """Resets all device registers to their default values."""

        self._control_byte |= EnableMode.MODE_RESET_REGS << 6
        self._write_one_register(KTD2052RegMap.REG_CONTROL, self._control_byte)
        self._control_byte = 0b00000000 if self._autobreathe else 0b10111100
        # R = 0x03, 0x06, 0x09, 0x0C
        # G = 0x04, 0x07, 0x0A, 0x0D
        # B = 0x05, 0x08, 0x0B, 0x0E
        # default Values in corresponding regs (RR, GG, BB)
        # The default for KTD2052A/C is 0x000000. For KTD2052B/D, it is 0x000040
        self._color1_no_scale = 0x000000 if self._autobreathe else 0x000040
        self._color2_no_scale = 0x000000 if self._autobreathe else 0x000040
        self._color3_no_scale = 0x000000 if self._autobreathe else 0x000040
        self._color4_no_scale = 0x000000 if self._autobreathe else 0x000040
        self._color1_scaled = None
        self._color2_scaled = None
        self._color3_scaled = None
        self._color4_scaled = None
        self._patterngen_control_byte = 0b00000000 if self._autobreathe else 0b11011111
        self._patterngen_rgb_config_regs = (
            {
                KTD2052RegMap.REG_PG_FADE: 0x00,
                KTD2052RegMap.REG_PG_RGB1: 0x00,
                KTD2052RegMap.REG_PG_RGB2: 0x00,
                KTD2052RegMap.REG_PG_RGB3: 0x00,
                KTD2052RegMap.REG_PG_RGB4: 0x00,
            }
            if self._autobreathe
            else {
                KTD2052RegMap.REG_PG_FADE: 0x07,
                KTD2052RegMap.REG_PG_RGB1: 0x07,
                KTD2052RegMap.REG_PG_RGB2: 0x07,
                KTD2052RegMap.REG_PG_RGB3: 0x07,
                KTD2052RegMap.REG_PG_RGB4: 0x07,
            }
        )
        self._patternCycles = 0b01000000 if self._autobreathe else 0x00

    def set_rgbx_color(
        self,
        hex_color: int,
        rgb_module: int = KTD2052RGBModuleSelect.RGB_MODULE_ALL,
        adjust_color: bool = True,
    ) -> None:
        """Sets the color of the specified RGB LED module

        Supports both with and without adjusting for sRGB (visual). Testing both is recommended.

        .. seealso::

            Page 11 and 17-18 of the KTD2061 Series datasheet for more details.

        .. note::

            If Day/Night are not enabled, setting the color will not turn on the rgb module.

            Fade0 will apply to reduce flicker if the colors are changed mid-pattern.

        :param hex_color: 24-bit hex color code in the format 0xRRGGBB
        :param rgb_module: RGB module to adjust the brightness of, see KTD2052_RGBModuleSelect
        :param adjust_color: adjusts the color values based on the SRGB lookup table if True
        :raise TypeError: If any parameter is not of the correct type (int, bool)
        :raise ValueError: If any parameter is not within the valid range
        """

        if not isinstance(hex_color, int):
            raise TypeError(f"hex_color must be an int, got {type(hex_color).__name__}")
        if hex_color < 0x000000 or hex_color > 0xFFFFFF:
            raise ValueError("hex_color must be a valid 24-bit hex color code")
        if not isinstance(rgb_module, int):
            raise TypeError(f"rgb_module must be an int, got {type(rgb_module).__name__}")
        if rgb_module not in range(1, 6):
            raise ValueError(
                "rgb_module must be a valid RGB module select value. See KTD2052_RGBModuleSelect"
            )
        if not isinstance(adjust_color, bool):
            raise TypeError(f"adjust_color must be a bool, got {type(adjust_color).__name__}")

        if rgb_module == KTD2052RGBModuleSelect.RGB_MODULE_ALL:
            modules = [1, 2, 3, 4]
        else:
            modules = [rgb_module]

        for rgb in modules:
            new_color = self._set_color(2052, rgb, hex_color, adjust_color)

            # equivalent of self._colorx_no_scale = hexColorCode
            setattr(self, f"_color{rgb}_no_scale", hex_color)
            setattr(self, f"_color{rgb}_scaled", None if not adjust_color else new_color)

    def set_colorx_led_brightness(
        self,
        led_sel: int = RGBSelectLed.MODULE,
        rgb_module: int = KTD2052RGBModuleSelect.RGB_MODULE_ALL,
        brightness_percent: int = 50,
    ) -> None:
        """Sets the brightness of colorX (R, G, B, All) according to the specified percentage.

        **Important**:
            Due to the KTD2052 being current controlled, the color tone WILL shift when adjusting
            brightness.

        .. note::

            If the color was not scaled to sRGB when setting using set_rgbX_color, the brightness
            adjustment may not be as expected. Also, the brightness can be adjusted even if the
            rgb module is not enabled.

        :param led_sel: LED to adjust the brightness of, see RGB_LED_Select
        :param rgb_module: RGB module to adjust the brightness of, see KTD2052_RGBModuleSelect
        :param brightness_percent: new brightness level (0 - 200)
        :raise TypeError: If any parameter is not of the correct type (int)
        :raise ValueError: If any parameter is not within the valid range
        """
        for param, name, valid_range in (
            (led_sel, "led_sel", 4),
            (brightness_percent, "brightness_percent", 200),
        ):
            if not isinstance(param, int):
                raise TypeError(f"{name} must be an int, got {type(param).__name__}")
            if param not in range(valid_range):
                raise ValueError(f"{name} must be a valid option")

        if rgb_module == KTD2052RGBModuleSelect.RGB_MODULE_ALL:
            modules = [1, 2, 3, 4]
        else:
            modules = [rgb_module]

        for rgb in modules:
            if getattr(self, f"_color{rgb}_scaled") is None:
                print(
                    f"Warning: Brightness may not adjust as expected since color of RGB module"
                    f" {rgb} is not scaled to sRGB"
                )

            color_scaled = getattr(self, f"_color{rgb}_scaled")
            color_hex_code = (
                color_scaled if color_scaled is not None else getattr(self, f"_color{rgb}_no_scale")
            )
            setattr(
                self,
                f"_color{rgb}_scaled",
                self._scale_rgb_led_brightness(
                    2052, rgb, color_hex_code, led_sel, brightness_percent
                ),
            )

    def pattern_gen_control(
        self,
        patterngen_mode: int | None = None,
        pattern_duration: int | None = None,
        patterngen_fade_rate1: int | None = None,
    ) -> None:
        """Configure the pattern generator (mode/pattern duration/fade rate1)

        .. seealso::

            Page 11, 15 of the KTD2052 Series datasheet for more details.
            Defaults are dependent on the part number.

        Recommended Quick Start settings is:
        .. code-block:: python

            patterngen_mode = KTD2052_PatternGenModes.GENERATE_4_PATTERNS
            pattern_duration = KTD2052_PatternTimeLen.DURATION_500MS
            patterngen_fade_rate1 = FadeRate.RATE_500MS

        If any of the below parameters are ``None`` (or omitted), it will use the
        existing values so that the register value is preserved

        :param patterngen_mode: amount of patterns generated, see KTD2052_PatternGenModes
        :param pattern_duration: duration of each pattern slot, see KTD2052_PatternTimeLen
        :param patterngen_fade_rate1: sets FadeRate1 (toggleable with FadeRate0), see FadeRate
        :raises TypeError: If any parameter is not of the correct type (int, None)
        :raises ValueError: If any parameter is not within the valid range
        """

        patterngen_mode = (
            (self._patterngen_control_byte >> 6) & 0b011
            if patterngen_mode is None
            else patterngen_mode
        )
        pattern_duration = (
            (self._patterngen_control_byte >> 3) & 0b111
            if pattern_duration is None
            else pattern_duration
        )
        patterngen_fade_rate1 = (
            (self._patterngen_control_byte >> 0) & 0b111
            if patterngen_fade_rate1 is None
            else patterngen_fade_rate1
        )

        for param, name, valid_range in (
            (patterngen_mode, "patterngen_mode", 4),
            (pattern_duration, "pattern_duration", 8),
            (patterngen_fade_rate1, "patterngen_fade_rate1", 8),
        ):
            if not isinstance(param, int):
                raise TypeError(f"{name} must be an int, got {type(param).__name__}")
            if param not in range(valid_range):
                raise ValueError(
                    f"{name} must be a valid {(valid_range - 1).bit_length()}-bit value"
                )

        self._patterngen_control_byte = (
            (patterngen_mode << 6) | (pattern_duration << 3) | patterngen_fade_rate1
        )
        self._write_one_register(KTD2052RegMap.REG_PG_CNTL, self._patterngen_control_byte)

    def pattern_slot_fade_selection(self, fade_option: int) -> None:
        """Select the fade option (fade_rate0 or fade_rate1) for each pattern slot.

        * fade_rate0: global fade rate      (0x02[2:0])
        * fade_rate1: pattern gen fade rate (0x0F[2:0])

        Set 0 for fade_rate0 and 1 for fade_rate1.
        Bit positions correspond with pattern slots (7 -> 0, left to right).

        :param fade_option: 8 bit value, use 0bXXXXXXXX notation for readability
        :raise TypeError: If fade_option is not an integer
        :raise ValueError: If fade_option is not a valid 8-bit value
        """
        if not isinstance(fade_option, int):
            raise TypeError(f"fade_option must be an int, got {type(fade_option).__name__}")
        if fade_option < 0 or fade_option > 255:
            raise ValueError(f"fade_option must be a valid 8-bit value")

        self._patterngen_rgb_config_regs[KTD2052RegMap.REG_PG_FADE] = fade_option
        self._write_one_register(KTD2052RegMap.REG_PG_FADE, fade_option)

    def pattern_configuration_slot(
        self,
        pattern_slot: int = 0,
        rgb1_on: bool = True,
        rgb2_on: bool = False,
        rgb3_on: bool = False,
        rgb4_on: bool = False,
    ) -> None:
        """Configure RGB Modules for the Pattern Generator by *Slot*

        The KTD2052 series contains a pattern generator with 8 max individual patterns.
        Each RGB channel can be independently controlled, fading on or off, per pattern slot.
        This functions controls the patterns by slot.
        * See pattern_configuration_rgb to control by rgb module

        .. hint::

            Use pattern_slot_fade_selection in tandem to configure the fade rates used per pattern

        :param pattern_slot: The slot number (0-7)
        :param rgb1_on: On Status for RGB1, default is True  (on)
        :param rgb2_on: On Status for RGB2, default is False (off)
        :param rgb3_on: On Status for RGB3, default is False (off)
        :param rgb4_on: On Status for RGB4, default is False (off)
        :raise TypeError: If any parameter is not of the correct type (int, bool)
        :raise ValueError: If any parameter is not within the valid range
        """

        if not isinstance(pattern_slot, int):
            raise TypeError(f"pattern_slot must be an int, got {type(pattern_slot).__name__}")
        if pattern_slot < 0 or pattern_slot > 7:
            raise ValueError(f"pattern_slot must be a valid 3-bit value")
        for param, name in (
            (rgb1_on, "rgb1_on"),
            (rgb2_on, "rgb2_on"),
            (rgb3_on, "rgb3_on"),
            (rgb4_on, "rgb4_on"),
        ):
            if not isinstance(param, bool):
                raise TypeError(f"{name} must be a boolean value, got {type(param).__name__}")

        rgb1_pattern_config = (
            self._patterngen_rgb_config_regs[KTD2052RegMap.REG_PG_RGB1] & ~(1 << pattern_slot)
        ) | (rgb1_on << pattern_slot)
        rgb2_pattern_config = (
            self._patterngen_rgb_config_regs[KTD2052RegMap.REG_PG_RGB2] & ~(1 << pattern_slot)
        ) | (rgb2_on << pattern_slot)
        rgb3_pattern_config = (
            self._patterngen_rgb_config_regs[KTD2052RegMap.REG_PG_RGB3] & ~(1 << pattern_slot)
        ) | (rgb3_on << pattern_slot)
        rgb4_pattern_config = (
            self._patterngen_rgb_config_regs[KTD2052RegMap.REG_PG_RGB4] & ~(1 << pattern_slot)
        ) | (rgb4_on << pattern_slot)

        self._write_one_register(KTD2052RegMap.REG_PG_RGB1, rgb1_pattern_config)
        self._write_one_register(KTD2052RegMap.REG_PG_RGB2, rgb2_pattern_config)
        self._write_one_register(KTD2052RegMap.REG_PG_RGB3, rgb3_pattern_config)
        self._write_one_register(KTD2052RegMap.REG_PG_RGB4, rgb4_pattern_config)
        self._patterngen_rgb_config_regs[KTD2052RegMap.REG_PG_RGB1] = rgb1_pattern_config
        self._patterngen_rgb_config_regs[KTD2052RegMap.REG_PG_RGB2] = rgb2_pattern_config
        self._patterngen_rgb_config_regs[KTD2052RegMap.REG_PG_RGB3] = rgb3_pattern_config
        self._patterngen_rgb_config_regs[KTD2052RegMap.REG_PG_RGB4] = rgb4_pattern_config

    def pattern_configuration_rgb(
        self,
        rgb_module: int = KTD2052RGBModuleSelect.RGB_MODULE_ALL,
        pattern_config: int = 0b00000000,
    ) -> None:
        """Configure RGB Modules for the Pattern Generator by *RGB*

        The KTD2052 series contains a pattern generator with 8 max individual patterns.
        Each RGB channel can be independently controlled, fading on or off, per pattern slot.
        This functions controls the patterns by rgb module.
        * See pattern_configuration_slot to control by pattern slot

        .. hint::

            Use pattern_slot_fade_selection to control the fade selection of each pattern slot

        :param fade_option: 8 bit value, use 0bXXXXXXXX notation for readability

        :param rgb_module: The RGB module number (1-4), see KTD2052_RGBModuleSelect
        :param pattern_config: 8 bit value, 1 = RGB ON. Use 0bXXXXXXXX notation for readability.
        :raise TypeError: If any parameter is not of the correct type (int)
        :raise ValueError: If any parameter is not within the valid range
        """

        if not isinstance(rgb_module, int):
            raise TypeError(f"rgb_module must be an int, got {type(rgb_module).__name__}")
        if rgb_module not in range(1, 6):
            raise ValueError(
                "rgbModule must be a valid RGB module select value. See KTD2052_RGBModuleSelect"
            )
        if not isinstance(pattern_config, int):
            raise TypeError(f"pattern_config must be a int, got {type(pattern_config).__name__}")
        if pattern_config < 0 or pattern_config > 255:
            raise ValueError("pattern_config must be a valid 8 bit integer")

        if rgb_module == KTD2052RGBModuleSelect.RGB_MODULE_ALL:
            for rgb_module_reg_addr in range(
                KTD2052RegMap.REG_PG_RGB1, KTD2052RegMap.REG_PG_RGB4 + 1
            ):
                self._write_one_register(rgb_module_reg_addr, pattern_config)
                self._patterngen_rgb_config_regs[rgb_module_reg_addr] = pattern_config
        else:
            rgb_module_reg_addr = KTD2052RegMap.REG_PG_RGB1 + (rgb_module - 1)
            self._write_one_register(rgb_module_reg_addr, pattern_config)
            self._patterngen_rgb_config_regs[rgb_module_reg_addr] = pattern_config

    def pattern_cycles_config_wdt(self, cycles: int) -> None:
        """Sets the repeating pattern cycles using the Watchdog Timer (WDT).

        * ``cycles =       0``: Timeout, patterns done.
        * ``0 < cycles < 255``: Number of cycles, counting down.
        * ``cycles =     255``: Infinitely repeating pattern.

        .. note::

            Must write twice to internally transfer & i2c acknowledge.

        :param cycles: Number of cycles for the WDT pattern. 255 cycles = infinitly repeating
        :raise TypeError: If cycles is not an integer
        :raise ValueError: If cycles is not within the valid range (0-255)
        """

        if not isinstance(cycles, int):
            raise TypeError(f"cycles must be an int, got {type(cycles).__name__}")
        if cycles < 0 or cycles > 255:
            raise ValueError("Max 254 Cycles, with 255 indicating infinite repetition")
        self._write_one_register(KTD2052RegMap.REG_PG_WDT, cycles)
        self._write_one_register(KTD2052RegMap.REG_PG_WDT, cycles)

    def check_pattern_cycles_remaining(self) -> int:
        """Checks the remaining cycles for the Watchdog Timer (WDT) pattern.

        * ``cycles =       0``: Timeout, patterns done.
        * ``0 < cycles < 255``: Number of cycles, counting down.
        * ``cycles =     255``: Infinitely repeating pattern.

        :returns: Number of remaining cycles
        """

        cycles = self._read_one_register(KTD2052RegMap.REG_PG_WDT)

        if cycles == 0:
            self._control_byte &= 0b00111111
            self._control_byte |= EnableMode.MODE_GLOBAL_OFF << 6

        # if cycles == 0:
        #     print("Watchdog Timer pattern has timed out.")
        # elif cycles < 255:
        #     print(f"{cycles} cycles remaining for Watchdog Timer pattern.")
        # else:
        #     print("Watchdog Timer pattern is infinitely repeating with no countdown.")

        return cycles


"""
###################################################################################################
# Kinetic RGB Product Classes #####################################################################
###################################################################################################
"""
# KTD2061 Series Products
KTD2061 = lambda i2c_bus: SeriesKTD2061(i2c_bus, slave_addr=0x68)
KTD2060 = lambda i2c_bus: SeriesKTD2061(i2c_bus, slave_addr=0x6B)
KTD2059 = lambda i2c_bus: SeriesKTD2061(i2c_bus, slave_addr=0x6A)
KTD2058 = lambda i2c_bus: SeriesKTD2061(i2c_bus, slave_addr=0x69)

# KTD2052 Series Products
KTD2052A = lambda i2c_bus: SeriesKTD2052(i2c_bus, slave_addr=0x74, autobreathe=False)
KTD2052B = lambda i2c_bus: SeriesKTD2052(i2c_bus, slave_addr=0x74, autobreathe=True)
KTD2052C = lambda i2c_bus: SeriesKTD2052(i2c_bus, slave_addr=0x75, autobreathe=False)
KTD2052D = lambda i2c_bus: SeriesKTD2052(i2c_bus, slave_addr=0x75, autobreathe=True)

try:  
    # Circuit Python
    from adafruit_bus_device.i2c_device import I2CDevice
    _CIRCUITPYTHON = True
except ImportError:
    _CIRCUITPYTHON = False
    # TOokDO: MicroPython Support
    # from machine import I2C, Pin

# Defines what import * imports
#   This will contain all enumerable classes
# Import product classes seperately
__all__ = [ "KTD2061_RegMap", "KTD2061_RGBModuleSelect", "KTD2052_RegMap", "KTD2052_RGBModuleSelect",
            "EnableMode", "CoolExtend_Temp",  "RGB_LED_Select", "FadeRate", "Common_Colors"]

""" 
    RGB Configuration for sRGB LEDs.
"""
# RGB maximum current settings per LED Temperature Derating, Ipulse(max) & per
#   good White Color Balance or the Application's Brightness requirement.
#   The sRGB color coordinates will be scaled by the below maximums.
_KTD2061_SERIES_RMAX = 120  # 120/8 = 15mA, limited to 60mA*25%=15mA red Ipulse, per Everbright
_KTD2061_SERIES_GMAX = 104  # 103/8 = 13mA, limited to 16mA up to Ta = 50C, per Everbright
_KTD2061_SERIES_BMAX = 128  # 128/8 = 16mA, limited to 16mA up to Ta = 50C, per Everbright

# In this case, 8mA is by brightness choice, but blue is increased for balance.
#   Generally, the Everbright RGB can run as high as 15mA for red
#   and 16mA for green and blue indefinitly up to Ta=50C,
#   per the manufacturer's recommendations.
_KTD2052_SERIES_RMAX = 64  # 64/8 = 8mA
_KTD2052_SERIES_GMAX = 64  # 64/8 = 8mA
_KTD2052_SERIES_BMAX = 80  # 80/8 = 10mA

# generate the scaled sRGB integer lists using floating-point precision
# math is per sRGB description in Wikipedia
_SRGB_ALPHA = 0.04045
_SRGB_PHI = 12.92
_SRGB_GAMMA = 2.4
_KTD2061_SERIES_SRED_LST = [0]
_KTD2061_SERIES_SGRN_LST = [0]
_KTD2061_SERIES_SBLU_LST = [0]
_KTD2052_SERIES_SRED_LST = [0]
_KTD2052_SERIES_SGRN_LST = [0]
_KTD2052_SERIES_SBLU_LST = [0]
for i in range(1, 24, 1):
    _KTD2061_SERIES_SRED_LST.append(round(((i/255.0)/_SRGB_PHI)*_KTD2061_SERIES_RMAX))
    _KTD2061_SERIES_SGRN_LST.append(round(((i/255.0)/_SRGB_PHI)*_KTD2061_SERIES_GMAX))
    _KTD2061_SERIES_SBLU_LST.append(round(((i/255.0)/_SRGB_PHI)*_KTD2061_SERIES_BMAX))
    _KTD2052_SERIES_SRED_LST.append(round(((i/255.0)/_SRGB_PHI)*_KTD2052_SERIES_RMAX))
    _KTD2052_SERIES_SGRN_LST.append(round(((i/255.0)/_SRGB_PHI)*_KTD2052_SERIES_GMAX))
    _KTD2052_SERIES_SBLU_LST.append(round(((i/255.0)/_SRGB_PHI)*_KTD2052_SERIES_BMAX))
for i in range(24, 256, 1):
    _KTD2061_SERIES_SRED_LST.append(round(pow((i/255.0 + _SRGB_ALPHA)/(1 + _SRGB_ALPHA), _SRGB_GAMMA)*_KTD2061_SERIES_RMAX))
    _KTD2061_SERIES_SGRN_LST.append(round(pow((i/255.0 + _SRGB_ALPHA)/(1 + _SRGB_ALPHA), _SRGB_GAMMA)*_KTD2061_SERIES_GMAX))
    _KTD2061_SERIES_SBLU_LST.append(round(pow((i/255.0 + _SRGB_ALPHA)/(1 + _SRGB_ALPHA), _SRGB_GAMMA)*_KTD2061_SERIES_BMAX))
    _KTD2052_SERIES_SRED_LST.append(round(pow((i/255.0 + _SRGB_ALPHA)/(1 + _SRGB_ALPHA), _SRGB_GAMMA)*_KTD2052_SERIES_RMAX))
    _KTD2052_SERIES_SGRN_LST.append(round(pow((i/255.0 + _SRGB_ALPHA)/(1 + _SRGB_ALPHA), _SRGB_GAMMA)*_KTD2052_SERIES_GMAX))
    _KTD2052_SERIES_SBLU_LST.append(round(pow((i/255.0 + _SRGB_ALPHA)/(1 + _SRGB_ALPHA), _SRGB_GAMMA)*_KTD2052_SERIES_BMAX))

"""
    KTD2061 Series Classes
"""
class KTD2061_RegMap:
    REG_ID      = 0x00
    REG_MONITOR = 0x01
    REG_CONTROL = 0x02
    REG_IRED0   = 0x03
    REG_IGRN0   = 0x04
    REG_IBLU0   = 0x05
    REG_IRED1   = 0x06
    REG_IGRN1   = 0x07
    REG_IBLU1   = 0x08
    REG_ISELA12 = 0x09
    REG_ISELA34 = 0x0A
    REG_ISELB12 = 0x0B
    REG_ISELB34 = 0x0C
    REG_ISELC12 = 0x0D
    REG_ISELC34 = 0x0E

class KTD2061_RGBModuleSelect:
    RGB_MODULE_A1  =  1
    RGB_MODULE_A2  =  2
    RGB_MODULE_A3  =  3
    RGB_MODULE_A4  =  4
    RGB_MODULE_B1  =  5
    RGB_MODULE_B2  =  6
    RGB_MODULE_B3  =  7
    RGB_MODULE_B4  =  8
    RGB_MODULE_C1  =  9
    RGB_MODULE_C2  = 10
    RGB_MODULE_C3  = 11
    RGB_MODULE_C4  = 12
    RGB_MODULE_ALL = 13

"""
    KTD2052 Series Classes
"""
class KTD2052_RegMap:
    REG_ID      = 0x00
    REG_MONITOR = 0x01
    REG_CONTROL = 0x02
    REG_IRED1   = 0x03
    REG_IGRN1   = 0x04
    REG_IBLU1   = 0x05
    REG_IRED2   = 0x06
    REG_IGRN2   = 0x07
    REG_IBLU2   = 0x08
    REG_IRED3   = 0x09
    REG_IGRN3   = 0x0A
    REG_IBLU3   = 0x0B
    REG_IRED4   = 0x0C
    REG_IGRN4   = 0x0D
    REG_IBLU4   = 0x0E
    REG_PG_CNTL = 0x0F
    REG_PG_FADE = 0x10
    REG_PG_RGB1 = 0x11
    REG_PG_RGB2 = 0x12
    REG_PG_RGB3 = 0x13
    REG_PG_RGB4 = 0x14
    REG_PG_WDT  = 0x15 # Requires 2 writes

class KTD2052_RGBModuleSelect:
    RGB_MODULE_1  =  1
    RGB_MODULE_2  =  2
    RGB_MODULE_3  =  3
    RGB_MODULE_4  =  4





""" 
    General Classes for RGB LED Control and Color Representation
"""
class EnableMode:
    MODE_GLOBAL_OFF = 0b00   
    MODE_NIGHT      = 0b01 # 0 - 1.5mA range
    MODE_DAY        = 0b10 # 0 - 24mA range (Normal Mode)
    MODE_RESET_REGS = 0b11 # Reset all Registers to Default

class CoolExtend_Temp:
    DEGREES_135C = 0b00
    DEGREES_120C = 0b01
    DEGREES_105C = 0b10
    DEGREES_90C  = 0b11

class FadeRate:
    RATE_31MS   = 0b000
    RATE_63MS   = 0b001
    RATE_125MS  = 0b010
    RATE_250MS  = 0b011
    RATE_500MS  = 0b100
    RATE_1000MS = 0b101
    RATE_2000MS = 0b110
    RATE_4000MS = 0b111

class RGB_LED_Select:
    RED    = 0
    GREEN  = 1
    BLUE   = 2
    MODULE = 3

class Common_Colors:
    BLACK      = 0x000000
    WHITE      = 0xFFFFFF
    RED        = 0xFF0000
    GREEN      = 0x00FF00
    BLUE       = 0x0000FF
    YELLOW     = 0xFFFF00
    CYAN       = 0x00FFFF
    MAGENTA    = 0xFF00FF
    SILVER     = 0xC0C0C0
    GRAY       = 0x808080
    MAROON     = 0x800000
    OLIVE      = 0x808000
    TEAL       = 0x008080
    NAVY       = 0x000080
    PURPLE     = 0x800080
    ORANGE     = 0xFFA500
    PINK       = 0xFFC0CB
    LIME       = 0x00FF00
    SKY_BLUE   = 0x87CEEB
    DARK_RED   = 0x8B0000
    DARK_GREEN = 0x006400
    DARK_BLUE  = 0x00008B
    GOLD       = 0xFFD700
    BEIGE      = 0xF5F5DC
    BROWN      = 0xA52A2A

"""
###########################################################################
# Kinetic RGB Parent Class  ###############################################
###########################################################################
# Validation should be handled by all functions call these
# Typically not for usage anywhere besides within Driver
"""
class Kinetic_LEDs:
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
        i2cRdPkt = bytearray(1)
        try:
            with device as i2cBus:
                i2cBus.write(bytes([regAddr]))
                i2cBus.readinto(i2cRdPkt)
            return i2cRdPkt[0]
        except OSError as e:
            raise OSError(f"I2C Read failed when reading Reg 0x{regAddr:02X}: {e}")
            

    def _lookUpScaledSRGB(self, seriesNum, hexColorCode):
        if seriesNum == 2061:
            return (_KTD2061_SERIES_SRED_LST[(hexColorCode >> 16) & 0xFF], 
                    _KTD2061_SERIES_SGRN_LST[(hexColorCode >>  8) & 0xFF], 
                    _KTD2061_SERIES_SBLU_LST[(hexColorCode >>  0) & 0xFF])
        elif seriesNum == 2052:
            return (_KTD2052_SERIES_SRED_LST[(hexColorCode >> 16) & 0xFF], 
                    _KTD2052_SERIES_SGRN_LST[(hexColorCode >>  8) & 0xFF], 
                    _KTD2052_SERIES_SBLU_LST[(hexColorCode >>  0) & 0xFF])
        else:
            raise ValueError("Unsupported Series. Only 2061 and 2052 are supported.")


    def _setColorOption(self, device, seriesNum, colorOption, hexColorCode, adjustColor):
        '''        
        Assumes correct input aside from color option. 
        Error checking should be done in inherited class methods, this is a private method that assumes valid input.
        
        Note: Handles both adjustment and non-adjustment of colors -> pay attention to return in inherited methods.
        :returns: final color hex code.
        '''
        
        if seriesNum == 2061:
            if (colorOption == 0):   
                registerGroup = [KTD2061_RegMap.REG_IRED0, KTD2061_RegMap.REG_IGRN0, KTD2061_RegMap.REG_IBLU0]
            elif (colorOption == 1): 
                registerGroup = [KTD2061_RegMap.REG_IRED1, KTD2061_RegMap.REG_IGRN1, KTD2061_RegMap.REG_IBLU1]
            else: 
                raise ValueError("colorOption must be 0 or 1 for 2061 Series")
        elif seriesNum == 2052:
            if (colorOption == 1):   
                registerGroup = [KTD2052_RegMap.REG_IRED1, KTD2052_RegMap.REG_IGRN1, KTD2052_RegMap.REG_IBLU1]
            elif (colorOption == 2): 
                registerGroup = [KTD2052_RegMap.REG_IRED2, KTD2052_RegMap.REG_IGRN2, KTD2052_RegMap.REG_IBLU2]
            elif (colorOption == 3): 
                registerGroup = [KTD2052_RegMap.REG_IRED3, KTD2052_RegMap.REG_IGRN3, KTD2052_RegMap.REG_IBLU3]
            elif (colorOption == 4): 
                registerGroup = [KTD2052_RegMap.REG_IRED4, KTD2052_RegMap.REG_IGRN4, KTD2052_RegMap.REG_IBLU4]
            else: 
                raise ValueError("colorOption must be 1, 2, 3, or 4 for 2052 Series")
        else:
            raise ValueError("Unsupported Series. Only 2061 and 2052 are supported.")
        
        if adjustColor:
            red, grn, blu = self._lookUpScaledSRGB(seriesNum, hexColorCode)
        else:
            red = (hexColorCode >> 16) & 0xFF
            grn = (hexColorCode >>  8) & 0xFF
            blu = (hexColorCode >>  0) & 0xFF
        self._writeOneRegister(device, registerGroup[0], red)
        self._writeOneRegister(device, registerGroup[1], grn)
        self._writeOneRegister(device, registerGroup[2], blu)
        
        return ((red << 16) | (grn << 8) | blu)


    def _scaleColorBrightness(self, device, seriesNum, colorOption, scaledColorHexCode, rgbSelect, newBrightnessPercent):        
        '''
        Always takes the sRGB value of the color as input -> Consistent Brightness 
        
        Note: Will clamp values scaled too high or too low to their respective values
        :returns: final color hex code after scale
        '''
        brightnessScale = newBrightnessPercent / 100
        
        if seriesNum == 2061:
            rMax = _KTD2061_SERIES_RMAX
            gMax = _KTD2061_SERIES_GMAX
            bMax = _KTD2061_SERIES_BMAX
            if (colorOption == 0):   
                registerGroup = [KTD2061_RegMap.REG_IRED0, KTD2061_RegMap.REG_IGRN0, KTD2061_RegMap.REG_IBLU0]
            elif (colorOption == 1): 
                registerGroup = [KTD2061_RegMap.REG_IRED1, KTD2061_RegMap.REG_IGRN1, KTD2061_RegMap.REG_IBLU1]
            else: 
                raise ValueError("colorOption must be 0 or 1 for 2061 Series")
        elif seriesNum == 2052:
            rMax = _KTD2052_SERIES_RMAX
            gMax = _KTD2052_SERIES_GMAX
            bMax = _KTD2052_SERIES_BMAX
            if (colorOption == 1):   
                registerGroup = [KTD2052_RegMap.REG_IRED1, KTD2052_RegMap.REG_IGRN1, KTD2052_RegMap.REG_IBLU1]
            elif (colorOption == 2): 
                registerGroup = [KTD2052_RegMap.REG_IRED2, KTD2052_RegMap.REG_IGRN2, KTD2052_RegMap.REG_IBLU2]
            elif (colorOption == 3): 
                registerGroup = [KTD2052_RegMap.REG_IRED3, KTD2052_RegMap.REG_IGRN3, KTD2052_RegMap.REG_IBLU3]
            elif (colorOption == 4): 
                registerGroup = [KTD2052_RegMap.REG_IRED4, KTD2052_RegMap.REG_IGRN4, KTD2052_RegMap.REG_IBLU4]
            else: 
                raise ValueError("colorOption must be 1, 2, 3, or 4 for 2052 Series")
        else:
            raise ValueError("Unsupported Series. Only 2061 and 2052 are supported.")
        
        red = (scaledColorHexCode >> 16) & 0xFF
        grn = (scaledColorHexCode >>  8) & 0xFF
        blu = (scaledColorHexCode >>  0) & 0xFF

        if (rgbSelect == RGB_LED_Select.MODULE):
            scaledRed = round(red * brightnessScale)
            scaledGrn = round(grn * brightnessScale)
            scaledBlu = round(blu * brightnessScale)
            
            if (scaledRed > rMax):
                scaledRed = rMax
                print("Warning: Red value scaled above maximum, clamping to max value")
            if (scaledGrn > gMax):
                scaledGrn = gMax
                print("Warning: Green value scaled above maximum, clamping to max value")
            if (scaledBlu > bMax):
                scaledBlu = bMax
                print("Warning: Blue value scaled above maximum, clamping to max value")
            newColor = ((scaledRed << 16) | (scaledGrn << 8) | scaledBlu)
            
        elif (rgbSelect == RGB_LED_Select.RED):
            scaledRed = round(red * brightnessScale)
            if (scaledRed > rMax): 
                scaledRed = rMax
                print("Warning: Red value scaled above maximum, clamping to max value")
            newColor = ((scaledRed << 16) | (grn << 8) | blu)
        
        elif (rgbSelect == RGB_LED_Select.GREEN):
            scaledGrn = round(grn * brightnessScale)
            if (scaledGrn > gMax): 
                scaledGrn = gMax
                print("Warning: Green value scaled above maximum, clamping to max value")
            newColor = ((red << 16) | (scaledGrn << 8) | blu)

        elif (rgbSelect == RGB_LED_Select.BLUE):
            scaledBlu = round(blu * brightnessScale)
            if (scaledBlu > bMax): 
                scaledBlu = bMax
                print("Warning: Blue value scaled above maximum, clamping to max value")
            newColor = ((red << 16) | (grn << 8) | scaledBlu)

        self._writeOneRegister(device, registerGroup[0], ((newColor >> 16) & 0xFF))
        self._writeOneRegister(device, registerGroup[1], ((newColor >>  8) & 0xFF))
        self._writeOneRegister(device, registerGroup[2], ((newColor >>  0) & 0xFF))

        return newColor

"""
###########################################################################
# KTD2061 Series Specific Class - inherits from Kinetic_LEDs ##############
###########################################################################
"""
class SERIES_KTD2061(Kinetic_LEDs):
    def __init__(self, i2cBus, slaveAddr = 0x68):
        super().__init__(i2cBus)
        self._address = slaveAddr
        self._device = I2CDevice(self._i2cBus, slaveAddr)
        self._rgbModuleControlRegs = {  KTD2061_RegMap.REG_ISELA12: 0x00, KTD2061_RegMap.REG_ISELA34: 0x00,
                                        KTD2061_RegMap.REG_ISELB12: 0x00, KTD2061_RegMap.REG_ISELB34: 0x00,
                                        KTD2061_RegMap.REG_ISELC12: 0x00, KTD2061_RegMap.REG_ISELC34: 0x00 }
        
        self._color0NoScale = 0x282828 # default Values in corresponding regs [0x03, 0x04, 0x05]
        self._color1NoScale = 0x606060 # default Values in corresponding regs [0x06, 0x07, 0x08]
        self._color0Scaled = None
        self._color1Scaled = None
        self._controlByte = 0
    
    def debug_print_all(self):
        for regAddr in range(0x02, 0x0F):
            print(f"Register 0x{regAddr:02X}: {bin(self._readOneRegister(self._device, regAddr))}")

    def check_device_status(self):
        '''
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
        '''
        idReg = self._readOneRegister(self._device, KTD2061_RegMap.REG_ID)
        if ((idReg >> 5) == 0b101) and ((idReg & 0b11111) == 0b00100):
            print(f"Kinetic Technologies Vendor ID {(idReg >> 5):b} confirmed")
            print(f"KTD2061 Series Die ID {(idReg & 0b11111):05b} confirmed.")
        else:
            print("Warning: Vendor ID does not match Kinetic or Die Id does not match KTD2061")
        
        statusReg = self._readOneRegister(self._device, KTD2061_RegMap.REG_MONITOR)
        if ((statusReg >> 4) == 0b0011 and statusReg & 0b1111 == 0):
            print("Die Revision indicates mass production and no faults detected, device status is good.")
        else:
            print("One or more issues detected in device status:")
            print(f"Die Revision: {(statusReg >> 4):04b} (Expected 0011 for mass production)")
            print(f"Short-Circuit Protection Status: {(statusReg >> 3) & 0b1} (Expected 0 for no shorts detected)")
            print(f"BrightExtend™ Dropout Status: {(statusReg >> 2) & 0b1} (Expected 0 for no dropout or BrightExtend™ not enabled)")
            print(f"CoolExtend™ Die Temperature Status: {(statusReg >> 1) & 0b1} (Expected 0 for die not hot or CoolExtend™ not active)")
            print(f"VCC Under-Voltage Lockout or Over Temperature Shutdown Status: {statusReg & 0b1} (Expected 0 for VCC above VUVLO and die not in thermal shutdown)")
        
        return idReg, statusReg


    def control_all_modes(self, enableMode = EnableMode.MODE_DAY, 
                                brightExtend = 1, 
                                coolExtend   = CoolExtend_Temp.DEGREES_105C, 
                                fadeRate     = FadeRate.RATE_500MS,):
        '''
        Sets the mode of the LEDS.
        Refer to page 9-10 of the datasheet for KTD2061 Series for more details
        
        :parm enableMode:   see EnableMode for options, default is MODE_DAY
        :parm brightExtend: 0 = Disabled, 1 = Enabled (default)
        :parm coolExtend:   see CoolExtend_Temp for options, default is DEGREES_105C
        :parm fadeRate:     see FadeRate for options, default is RATE_500MS
        '''
        for param, name, validRange in ((enableMode, "enableMode", 4), 
                                        (brightExtend, "brightExtend", 2), 
                                        (coolExtend, "coolExtend", 4), 
                                        (fadeRate, "fadeRate", 8)):
            if not isinstance(param, int):
                raise TypeError(f"{name} must be an int, got {type(param).__name__}")
            if param not in range(validRange):
                raise ValueError(f"{name} must be a valid {(validRange-1).bit_length()}-bit value")
            
        self._controlByte = (enableMode << 6) | (brightExtend << 5) | (coolExtend << 3) | fadeRate            
        self._writeOneRegister(self._device, KTD2061_RegMap.REG_CONTROL, self._controlByte)

    def control_all_rgb_modules(self, enableMode, fadeRate):
        '''
        Turns on/off all 12 RGB LED Modules simultaneously, with fade rate applying.
        Do not use this function to reset part.
        Refer to page 9, 11 of the datasheet for KTD2061 Series for more details
        
        Note: 
            If RGB Modules are selectively enabled off, neither Day nor Night Mode will turn on those modules
            By the same Principle, if color0/color1 are set to 0x000000, 
                neither Day nor Night mode will turn on the modules using those.
        :parm enableMode:   see EnableMode for options, limited to first 3
        :parm fadeRate:     see FadeRate for options
        '''
        for param, name, validRange in ((enableMode, "enableMode", 3), (fadeRate, "fadeRate", 8)):
            if not isinstance(param, int):
                raise TypeError(f"{name} must be an int, got {type(param).__name__}")
            if param not in range(validRange):
                raise ValueError(f"{name} must be a valid {(validRange-1).bit_length()}-bit value")
        
        self._controlByte = (self._controlByte & 0b00111000) | ((enableMode << 6) | (fadeRate))
        self._writeOneRegister(self._device, KTD2061_RegMap.REG_CONTROL, self._controlByte)

    def control_fade_rate_only(self, fadeRate):
        '''
        Sets the fade rate of the LEDS.
        Refer to page 10 of the datasheet for KTD2061 Series for more details
        
        :parm fadeRate: see FadeRate for options
        '''
        if not isinstance(fadeRate, int):
            raise TypeError(f"fadeRate must be an int, got {type(fadeRate).__name__}")
        if fadeRate not in range(8):
            raise ValueError("fadeRate must be a valid FadeRate option (3-bit value)")

        self._controlByte = (self._controlByte & 0b11111000) | fadeRate
        self._writeOneRegister(self._device, KTD2061_RegMap.REG_CONTROL, self._controlByte)

    def control_reset_device_to_defaults(self):
        '''
        Resets all device registers to their default values.
        '''
        self._writeOneRegister(self._device, KTD2061_RegMap.REG_CONTROL, (self._controlByte | (EnableMode.MODE_RESET_REGS << 6)))
        self._color0NoScale = 0x282828 # default Values in corresponding regs [0x03, 0x04, 0x05] (RR, GG, BB)
        self._color1NoScale = 0x606060 # default Values in corresponding regs [0x06, 0x07, 0x08] (RR, GG, BB)
        self._color0Scaled = None
        self._color1Scaled = None
        self._controlByte = 0
        self._rgbModuleControlRegs = {  KTD2061_RegMap.REG_ISELA12: 0x00, KTD2061_RegMap.REG_ISELA34: 0x00,
                                        KTD2061_RegMap.REG_ISELB12: 0x00, KTD2061_RegMap.REG_ISELB34: 0x00,
                                        KTD2061_RegMap.REG_ISELC12: 0x00, KTD2061_RegMap.REG_ISELC34: 0x00 }


    def set_color0(self, hexColorCode, adjustColor = True):
        '''
        Sets the color of RGBColorOption0 (R0, G0, B0)
        This can be used in tandem with set_color1 to create an array of colors.
        Supports both with and without adjusting for sRGB (visual)
            Please try out with and without adjusting for better understanding 
        
        Refer page 11 and 17-18 of the datasheet for KTD2061 Series for more details.
        
        :parm hexColorCode: 24-bit hex color code in the format 0xRRGGBB
        :parm adjustColor: adjusts the color values based on the SRGB lookup table if True
        '''
        if not isinstance(hexColorCode, int):
            raise TypeError(f"hexColorCode must be an int, got {type(hexColorCode).__name__}")
        if hexColorCode < 0x000000 or hexColorCode > 0xFFFFFF:
            raise ValueError("hexColorCode must be a valid 24-bit hex color code")
        newColor = self._setColorOption(self._device, 2061, 0, hexColorCode, adjustColor)
        
        self._color0NoScale = hexColorCode
        self._color0Scaled = None if not adjustColor else newColor

    def set_color1(self, hexColorCode, adjustColor = True):
        '''
        Sets the color of RGBColorOption1 (R1, G1, B1).
        This can be used in tandem with set_color0 to create an array of colors.
        Supports both with and without adjusting for sRGB (visual)
            Please try out with and without adjusting for better understanding 
        Refer page 11 and 17-18 of the datasheet for KTD2061 Series for more details.
        
        :parm hexColorCode: 24-bit hex color code in the format 0xRRGGBB
        :parm adjustColor: adjusts the color values based on the SRGB lookup table if True
        '''
        if not isinstance(hexColorCode, int):
            raise TypeError(f"hexColorCode must be an int, got {type(hexColorCode).__name__}")
        if hexColorCode < 0x000000 or hexColorCode > 0xFFFFFF:
            raise ValueError("hexColorCode must be a valid 24-bit hex color code")
        newColor = self._setColorOption(self._device, 2061, 1, hexColorCode, adjustColor)
        
        self._color1NoScale = hexColorCode
        self._color1Scaled = None if not adjustColor else newColor
    
    
    def decrease_color0_brightness(self, rgbSelect = RGB_LED_Select.MODULE, newBrightnessPercent = 75):
        '''
        Decreases the brightness of RGBColorOption0 by the specified percentage.
        Note: If the color was not scaled to sRGB when setting using set_color0, the brightness adjustment may not be as expected.
        
        :parm rgbSelect: The color channel(s) to decrease the brightness of, see RGB_LED_Select for options, default is ALL
        :parm newBrightness: The new brightness level (0 - 100), default is 75%
        '''
        for param, name, validRange in ((rgbSelect, "rgbSelect", 4), (newBrightnessPercent, "newBrightness", 101)):
            if not isinstance(param, int):
                raise TypeError(f"{name} must be an int, got {type(param).__name__}")
            if (param not in range(validRange)):
                raise ValueError(f"{name} must be a valid option")
        
        if self._color0Scaled is None:
            print("Warning: Brightness may not adjust as expected since color is not scaled to sRGB")
        
        colorHexCode = self._color0Scaled if self._color0Scaled is not None else self._color0NoScale
        self._color0Scaled = self._scaleColorBrightness(self._device, 2061, 0, colorHexCode, rgbSelect, newBrightnessPercent)

    def decrease_color1_brightness(self, rgbSelect = RGB_LED_Select.MODULE, newBrightnessPercent = 75):
        '''
        Decreases the brightness of RGBColorOption1 by the specified percentage.
        Note: If the color was not scaled to sRGB when setting using set_color1, the brightness adjustment may not be as expected.
        
        :parm rgbSelect: The color channel(s) to decrease the brightness of, see RGB_LED_Select for options, default is ALL
        :parm newBrightness: The new brightness level (0 - 100), default is 75%
        '''
        for param, name, validRange in ((rgbSelect, "rgbSelect", 4), (newBrightnessPercent, "newBrightness", 101)):
            if not isinstance(param, int):
                raise TypeError(f"{name} must be an int, got {type(param).__name__}")
            if (param not in range(validRange)):
                raise ValueError(f"{name} must be a valid option")
        
        if self._color1Scaled is None:
            print("Warning: Brightness may not adjust as expected since color is not scaled to sRGB")

        colorHexCode = self._color1Scaled if self._color1Scaled is not None else self._color1NoScale
        self._color1Scaled = self._scaleColorBrightness(self._device, 2061, 1, colorHexCode, rgbSelect, newBrightnessPercent)


    def increase_color0_brightness(self, rgbSelect = RGB_LED_Select.MODULE, newBrightnessPercent = 125):
        '''
        Increases the brightness of RGBColorOption0 by the specified percentage.
        Note: If the color was not scaled to sRGB when setting using set_color0, the brightness adjustment may not be as expected.

        :parm rgbSelect: The color channel(s) to decrease the brightness of, see RGB_LED_Select for options, default is ALL
        :parm newBrightness: The new brightness level (100 - 200), default is 25% brighter
        '''
        if not isinstance(rgbSelect, int):
            raise TypeError(f"rgbSelect must be an int, got {type(rgbSelect).__name__}")
        elif not isinstance(newBrightnessPercent, int):
            raise TypeError(f"newBrightnessPercent must be an int, got {type(newBrightnessPercent).__name__}")
        if rgbSelect not in range(4):
            raise ValueError("rgbSelect must be a valid option")
        elif newBrightnessPercent not in range(100, 201):
            raise ValueError("newBrightnessPercent must be between 100 and 200")
        
        if self._color0Scaled is None:
            print("Warning: Brightness may not adjust as expected since color is not scaled to sRGB")
        
        colorHexCode = self._color0Scaled if self._color0Scaled is not None else self._color0NoScale
        self._color0Scaled = self._scaleColorBrightness(self._device, 2061, 0, colorHexCode, rgbSelect, newBrightnessPercent)

    def increase_color1_brightness(self, rgbSelect = RGB_LED_Select.MODULE, newBrightnessPercent = 125):
        '''
        Increases the brightness of RGBColorOption1 by the specified percentage.
        Note: If the color was not scaled to sRGB when setting using set_color1, the brightness adjustment may not be as expected.

        :parm rgbSelect: The color channel(s) to decrease the brightness of, see RGB_LED_Select for options, default is ALL
        :parm newBrightness: The new brightness level (100 - 200), default is 25% brighter
        '''
        if not isinstance(rgbSelect, int):
            raise TypeError(f"rgbSelect must be an int, got {type(rgbSelect).__name__}")
        elif not isinstance(newBrightnessPercent, int):
            raise TypeError(f"newBrightnessPercent must be an int, got {type(newBrightnessPercent).__name__}")
        if rgbSelect not in range(4):
            raise ValueError("rgbSelect must be a valid option")
        elif newBrightnessPercent not in range(100, 201):
            raise ValueError("newBrightnessPercent must be between 100 and 200")
        
        if self._color1Scaled is None:
            print("Warning: Brightness may not adjust as expected since color is not scaled to sRGB")

        colorHexCode = self._color1Scaled if self._color1Scaled is not None else self._color1NoScale
        self._color1Scaled = self._scaleColorBrightness(self._device, 2061, 1, colorHexCode, rgbSelect, newBrightnessPercent)

    def set_RGB_module_color_sel(self, rgbModuleNum = KTD2061_RGBModuleSelect.RGB_MODULE_A1, 
                                        redColorOption = 0, grnColorOption = 0, bluColorOption = 0):
        '''
        Controls each of the 12 RGB Modules individually.
        Each RGB LED can be set seperately between color0 and color1, allowing for a wide array of colors across the modules.
        Refer to page 11, 19-21 of the datasheet for KTD2061 Series for more details
        
        :parm moduleNum: The RGB module to control, see KTD2061_RGBModuleSelect & datasheet for options, default is RGB_MODULE_A1
        :parm redColorOption: The red   RGBColorOption to output on the module, 0 or 1, default is 0
        :parm grnColorOption: The green RGBColorOption to output on the module, 0 or 1, default is 0
        :parm bluColorOption: The blue  RGBColorOption to output on the module, 0 or 1, default is 0
        '''
        
        if not isinstance(rgbModuleNum, int):
            raise TypeError(f"rgbModuleNum must be an int, got {type(rgbModuleNum).__name__}")
        if rgbModuleNum not in range(1, 14):
            raise ValueError("rgbModuleNum must be a valid selection.")
        
        for param, name, validRange in ((redColorOption, "redColorOption", 2), 
                                        (grnColorOption, "grnColorOption", 2), 
                                        (bluColorOption, "bluColorOption", 2)):
            if not isinstance(param, int):
                raise TypeError(f"{name} must be an int, got {type(param).__name__}")
            if (param not in range(validRange)):
                raise ValueError(f"{name} must be either 0 or 1")
        
        if rgbModuleNum == KTD2061_RGBModuleSelect.RGB_MODULE_ALL:
            rgbConfigVal = ((self._rgbModuleControlRegs[regAddr] & (0b10001000)) | 
                            ((redColorOption << 6) | (grnColorOption << 5) | (bluColorOption << 4)) | 
                            ((redColorOption << 2) | (grnColorOption << 1) | (bluColorOption << 0)))
            for selRegAddr in range(0x09, 0x0F):
                self._rgbModuleControlRegs[selRegAddr] = rgbConfigVal
                self._writeOneRegister(self._device, selRegAddr, rgbConfigVal)
            
        else:             
            # each controls a pair of rgb modules
            regAddr = KTD2061_RegMap.REG_ISELA12 + ((rgbModuleNum - 1) // 2)
            if (rgbModuleNum % 2 != 0):
                rgbConfigVal = ((self._rgbModuleControlRegs[regAddr] & 0b10001111 ) | 
                                                                ((redColorOption << 6) | 
                                                                (grnColorOption << 5) | 
                                                                (bluColorOption << 4)))
            else:
                rgbConfigVal = ((self._rgbModuleControlRegs[regAddr] & 0b11111000) | 
                                                                ((redColorOption << 2) | 
                                                                (grnColorOption << 1) | 
                                                                (bluColorOption << 0)))
            self._rgbModuleControlRegs[regAddr] = rgbConfigVal
            self._writeOneRegister(self._device, regAddr, rgbConfigVal)

    def set_RGB_module_to_off(self, rgbModuleNum = KTD2061_RGBModuleSelect.RGB_MODULE_A1):
        '''
        Fades off selected RGB module.
        
        :parm moduleNum:  The RGB module to control, see KTD2061_RGBModuleSelect & datasheet for options, default is RGB_MODULE_A1
        # :parm fadeRate: See FadeRate for options, default is RATE_500MS
        '''
        if not isinstance(rgbModuleNum, int):
            raise TypeError(f"rgbModuleNum must be an int, got {type(rgbModuleNum).__name__}")
        if rgbModuleNum not in range(1, 14):
            raise ValueError("rgbModuleNum must be a valid selection.")
        # if not isinstance(fadeRate, int):
        #     raise TypeError(f"fadeRate must be an int, got {type(fadeRate).__name__}")
        # if fadeRate not in range(8):
        #     raise ValueError("fadeRate must be a valid selection.")
        
        # self.control_fade_rate_only(fadeRate)
        if rgbModuleNum == KTD2061_RGBModuleSelect.RGB_MODULE_ALL:
            for selRegAddr in range(0x09, 0x0F):
                rgbConfigVal = self._rgbModuleControlRegs[selRegAddr] &~(0b10001000)
                self._rgbModuleControlRegs[selRegAddr]= rgbConfigVal
                self._writeOneRegister(self._device, selRegAddr, rgbConfigVal)
        else:
            regAddr = KTD2061_RegMap.REG_ISELA12 + ((rgbModuleNum - 1) // 2)
            if (rgbModuleNum % 2 != 0):
                rgbConfigVal = self._rgbModuleControlRegs[regAddr] &~(0b10000000)

            else:
                rgbConfigVal = self._rgbModuleControlRegs[regAddr] &~(0b00001000)
            
            self._rgbModuleControlRegs[regAddr] = rgbConfigVal
            self._writeOneRegister(self._device, regAddr, rgbConfigVal)

    def set_RGB_module_to_on(self,  rgbModuleNum = KTD2061_RGBModuleSelect.RGB_MODULE_A1):
        '''
        Fades on selected RGB module.
        
        :parm moduleNum: The RGB module to control, see KTD2061_RGBModuleSelect & datasheet for options, default is RGB_MODULE_A1
        :parm fadeRate:  See FadeRate for options, default is RATE_500MS
        '''
        if not isinstance(rgbModuleNum, int):
            raise TypeError(f"rgbModuleNum must be an int, got {type(rgbModuleNum).__name__}")
        if rgbModuleNum not in range(1, 14):
            raise ValueError("rgbModuleNum must be a valid selection.")

        if rgbModuleNum == KTD2061_RGBModuleSelect.RGB_MODULE_ALL:
            for selRegAddr in range(0x09, 0x0F):
                rgbConfigVal = self._rgbModuleControlRegs[selRegAddr] | 0b10001000
                self._rgbModuleControlRegs[selRegAddr]= rgbConfigVal
                self._writeOneRegister(self._device, selRegAddr, rgbConfigVal)
        else:
            regAddr = KTD2061_RegMap.REG_ISELA12 + ((rgbModuleNum - 1) // 2)
            if (rgbModuleNum % 2 != 0):
                rgbConfigVal = self._rgbModuleControlRegs[regAddr] | 0b10000000
            else:
                rgbConfigVal = self._rgbModuleControlRegs[regAddr] | 0b00001000
            
            self._rgbModuleControlRegs[regAddr] = rgbConfigVal
            self._writeOneRegister(self._device, regAddr, rgbConfigVal)




class SERIES_KTD2052(Kinetic_LEDs):
    def __init__(self, i2cBus, slaveAddr = 0x74, AutoBreathe = False):
        super().__init__(i2cBus)
        self._address = slaveAddr
        self._device = I2CDevice(self._i2cBus, slaveAddr)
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
        self._rgbPatternGenConfigRegs = ({  KTD2052_RegMap.REG_PG_FADE: 0x00,
                                            KTD2052_RegMap.REG_PG_RGB1: 0x00, KTD2052_RegMap.REG_RGB2: 0x00,
                                            KTD2052_RegMap.REG_PG_RGB3: 0x00, KTD2052_RegMap.REG_RGB4: 0x00 } 
                                        if AutoBreathe else 
                                        {   KTD2052_RegMap.REG_PG_FADE: 0x07,
                                            KTD2052_RegMap.REG_PG_RGB1: 0x07, KTD2052_RegMap.REG_RGB2: 0x07,
                                            KTD2052_RegMap.REG_PG_RGB3: 0x07, KTD2052_RegMap.REG_RGB4: 0x07 })

    def debug_print_all(self):
        for regAddr in range(0x02, 0x15):
            print(f"Register 0x{regAddr:02X}: {bin(self._readOneRegister(self._device, regAddr))}")

    def check_device_status(self):
        '''
        Please refer to page 9, 10, and 16 of the KTD2061 Series datasheet for more details.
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
        '''
        idReg = self._readOneRegister(self._device, KTD2052_RegMap.REG_ID)
        if (idReg >> 5) == 0b101: 
            print(f"Kinetic Technologies Vendor ID {(idReg >> 5):b} confirmed")
        if (idReg & 0b11111) == 0b00110:
            print(f"KTD2052A/C Series Die ID {(idReg & 0b11111):05b} confirmed.")
        elif (idReg & 0b11111) == 0b00111:
            print(f"KTD2052B/D Series Die ID {(idReg & 0b11111):05b} confirmed.")
        else:
            print("Warning: Vendor ID does not match Kinetic or Die Id does not match KTD2052")
        
        statusReg = self._readOneRegister(self._device, KTD2052_RegMap.REG_MONITOR)
        if statusReg & 0b1111 == 0:
            print("No faults detected, device status is good.")
        else:
            print("One or more issues detected in device status:")
            print(f"Short-Circuit Protection Status: {(statusReg >> 3) & 0b1} (Expected 0 for no shorts detected)")
            print(f"BrightExtend™ Dropout Status: {(statusReg >> 2) & 0b1} (Expected 0 for no dropout or BrightExtend™ not enabled)")
            print(f"CoolExtend™ Die Temperature Status: {(statusReg >> 1) & 0b1} (Expected 0 for die not hot or CoolExtend™ not active)")
            print(f"VCC Under-Voltage Lockout or Over Temperature Shutdown Status: {statusReg & 0b1} (Expected 0 for VCC above VUVLO and die not in thermal shutdown)")
        
        return idReg, statusReg

    def config_WDT_pattern_cycles(self, cycles):
        '''
        Configures the Watchdog Timer (WDT) pattern cycles.
        
        Note: must write twice to internally transfer & i2c acknowledge.
        :param cycles: Number of cycles for the WDT pattern. 255 cycles = infinitly repeating
        '''
        if not isinstance(cycles, int):
            raise TypeError(f"cycles must be an int, got {type(cycles).__name__}")
        if cycles < 0 or cycles > 255:
            raise ValueError("You can only have 0-254 cycles, with 255 indicating infinite repetition")
        self._writeOneRegister(self._device, KTD2052_RegMap.REG_WDT_PATTERN, cycles)
        self._writeOneRegister(self._device, KTD2052_RegMap.REG_WDT_PATTERN, cycles)
    
    def check_WDT_pattern_cycles_remaining(self):
        '''
        Checks the remaining cycles for the Watchdog Timer (WDT) pattern.
        
        :returns: Number of remaining cycles 
                    0: Timed Out
                    1-254: Cycles Remaining
                    255: Infinitely Repeating, No Countdown
        '''
        cycles = self._readOneRegister(self._device, KTD2052_RegMap.REG_WDT_PATTERN)
        if (cycles == 0):
            print("Watchdog Timer pattern has timed out.")
        elif (cycles < 255):
            print(f"{cycles} cycles remaining for Watchdog Timer pattern.")
        else:
            print("Watchdog Timer pattern is infinitely repeating with no countdown.")

        return cycles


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

"""
#################################################
# README ########################################
#################################################
# KTD2061 Line Example Software
#     by Alexander Huey, Kinetic Technologies
#     Revision 1.00 - March 12th, 2026
#
# This file contains example QTPY RP2040 code using the 
#   Kinetic RGB driver for the KTD2061 Product Line.
# 
# Refer to Kinetic_RGB.py for all definitions for KineticRGB.<FunctionName>
# Additionally, Kinetic_RGB.py handles all input validation for function inputs
# For quick modifications, search up "##"
#   All important lines to be changed are marked with said symbol
"""

# module imports
import time
import board
import busio                                                     

from Kinetic_RGB import *
from Kinetic_RGB import KTD2061                                 ## Import Product Class

_i2cbus = busio.I2C(board.SCL1,board.SDA1,frequency=100000)     
KineticRGB = KTD2061(_i2cbus)                                   ## Assign Bus to Class


# Functions Begin ========================================================================================================================================
def allRGB_normalMode(fadeRate):
    # KineticRGB.global_control(enableMode=EnableMode.MODE_DAY, brightExtend=1, coolExtend=CoolExtend_Temp.DEGREES_105C, fadeRate=fadeRate)
    KineticRGB.global_control(EnableMode.MODE_DAY, fadeRate = fadeRate)

def allRGB_nightMode(fadeRate):
    # KineticRGB.global_control(enableMode=EnableMode.MODE_NIGHT, brightExtend=1, coolExtend=CoolExtend_Temp.DEGREES_105C, fadeRate=fadeRate)
    KineticRGB.global_control(EnableMode.MODE_NIGHT, fadeRate = fadeRate)

def allRGB_off(fadeRate):
    # KineticRGB.global_control(enableMode=EnableMode.MODE_GLOBAL_OFF, brightExtend=1, coolExtend=CoolExtend_Temp.DEGREES_105C, fadeRate=fadeRate)
    KineticRGB.global_control(EnableMode.MODE_GLOBAL_OFF, fadeRate = fadeRate)
    KineticRGB.set_RGB_module_to_off(KTD2061_RGBModuleSelect.RGB_MODULE_ALL)

def global_reset():
    KineticRGB.global_reset_to_defaults()

def color_mix_example(fade, delay, r0, g0, b0, r1, g1, b1):
    color0 = r0 << 16 | g0 << 8 | b0 # create the RGB hex code
    color1 = r1 << 16 | g1 << 8 | b1 # create the RGB hex code
    
    allRGB_off(fade)    # Have all LEDs off
    for i in range(8):  # Set up all 8 color options
        bluOption = (i >> 0) & 1
        grnOption = (i >> 1) & 1
        redOption = (i >> 2) & 1
        
        moduleNum = i + 2 if (i < 4) else i + 4 # 8 Options -> Modules 2, 3, 4, 5, 8, 9, 10, 11
        KineticRGB.set_RGB_module_colorMix(moduleNum, redOption, grnOption, bluOption)
        KineticRGB.set_RGB_module_to_on(moduleNum)
    
    print("Showing SRGB Adjustment")
    KineticRGB.set_color0(color0, True)
    KineticRGB.set_color1(color1, True)
    allRGB_normalMode(fade) # Show SRGB colors in normal mode
    time.sleep(delay)
    allRGB_nightMode(fade) # Show SRGB colors in night mode
    time.sleep(delay)
    
    print("Showing no SRGB Adjustment")
    allRGB_normalMode(fade)
    KineticRGB.set_color0(color0, False)
    KineticRGB.set_color1(color1, False)
    time.sleep(delay)
    allRGB_nightMode(fade)
    time.sleep(delay)
    
    allRGB_off(fade)

def brightness_adjustment_example(fade, delay):
    allRGB_off(fade)
    KineticRGB.set_color1(0xFFFFFF)
    KineticRGB.set_RGB_module_colorMix(KTD2061_RGBModuleSelect.RGB_MODULE_ALL, 1, 1, 1)
    KineticRGB.set_RGB_module_to_on(KTD2061_RGBModuleSelect.RGB_MODULE_ALL, fadeRate = fade)
    allRGB_normalMode(fade)
    
    # remember, blue > green > red in terms of intensity/strength
    print("decrease blue")
    for _ in range(3):
        KineticRGB.set_color1_LED_brightness(RGB_LED_Select.BLUE, 50)  # decrease current brightness by 50%
        time.sleep(delay)
        
    print("decrease green")
    for _ in range(3):
        KineticRGB.set_color1_LED_brightness(RGB_LED_Select.GREEN, 50) # decrease current brightness by 50%
        time.sleep(delay)

    print("decrease red")
    for _ in range(3):
        KineticRGB.set_color1_LED_brightness(RGB_LED_Select.RED, 50)   # decrease current brightness by 50%
        time.sleep(delay)
    
    print("increase all")
    for _  in range(3):
        KineticRGB.set_color1_LED_brightness(RGB_LED_Select.MODULE, 150) # Restore to original color by increasing brightness
        time.sleep(delay)
    
    allRGB_off(fade)

# SetUp Defaults
global_reset()
KineticRGB.global_control(  enableMode = EnableMode.MODE_DAY, 
                            brightExtend = 1,
                            coolExtend = CoolExtend_Temp.DEGREES_105C,
                            fadeRate = None
                        )
KineticRGB.check_device_status()
allRGB_off(FadeRate.RATE_63MS)
while True:
    print("All Combinations of Color0 and Color1 Example (with and without SRGB)")
    color_mix_example(FadeRate.RATE_63MS, 2, 127, 127, 127, 255, 255, 255)
    time.sleep(5)
    print("Brightness Adjustment Example")
    brightness_adjustment_example(FadeRate.RATE_63MS, 1)


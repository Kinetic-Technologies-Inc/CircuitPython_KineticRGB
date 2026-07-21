'''
#################################################
# README ########################################
#################################################

# KTD2061 Line Example Software
#     by Alexander Huey, Kinetic Technologies
#     Revision 1.00 - March 12th, 2026
#
# 
# 
# Refer to Kinetic_RGB.py for all definitions for KineticRGB.<FunctionName>
# Additionally, Kinetic_RGB.py handles all input validation for function inputs
# For quick modifications, search up "##"
#   All important lines to be changed are marked with said symbol
'''

# module imports
import time
import random
import board
import busio                                               # QtPy RP2040 only

from Kinetic_RGB import *
from Kinetic_RGB import KTD2061

# RP2040 STEMMA connector
_i2cbus = busio.I2C(board.SCL1,board.SDA1,frequency=100000)     # QtPy RP2040 only
KineticRGB = KTD2061(_i2cbus)

# Default Settings
KineticRGB.global_control(  enableMode = EnableMode.MODE_DAY, 
                            brightExtend = 1,
                            coolExtend = CoolExtend_Temp.DEGREES_105C,
                            fadeRate = FadeRate.RATE_4000MS
                        )

# Functions Begin ========================================================================================================================================
def allRGB_normalMode(fadeRate):
    KineticRGB.global_control(EnableMode.MODE_DAY, fadeRate = fadeRate)
    # KineticRGB.global_control(enableMode=EnableMode.MODE_DAY, brightExtend=1, coolExtend=CoolExtend_Temp.DEGREES_105C, fadeRate=fadeRate)

def allRGB_nightMode(fadeRate):
    KineticRGB.global_control(EnableMode.MODE_NIGHT, fadeRate = fadeRate)
    # KineticRGB.global_control(enableMode=EnableMode.MODE_NIGHT, brightExtend=1, coolExtend=CoolExtend_Temp.DEGREES_105C, fadeRate=fadeRate)

def allRGB_off(fadeRate):
    KineticRGB.global_control(EnableMode.MODE_GLOBAL_OFF, fadeRate = fadeRate)
    KineticRGB.set_RGB_module_to_off(KTD2061_RGBModuleSelect.RGB_MODULE_ALL)

    # KineticRGB.global_control(enableMode=EnableMode.MODE_GLOBAL_OFF, brightExtend=1, coolExtend=CoolExtend_Temp.DEGREES_105C, fadeRate=fadeRate)

def global_reset():
    KineticRGB.global_reset_to_defaults()

def all_color_mixes(fade, delay, r0, g0, b0, r1, g1, b1):
    color0 = r0 << 16 | g0 << 8 | b0
    color1 = r1 << 16 | g1 << 8 | b1
    
    allRGB_off(fade)    # Have all LEDs off
    for i in range(8):  # Set up all 8 color options
        bluOption = (i >> 0) & 1
        grnOption = (i >> 1) & 1
        redOption = (i >> 2) & 1
        
        moduleNum = i + 2 if (i < 4) else i + 4 # 8 Options -> Modules 2, 3, 4, 5, 8, 9, 10, 11
        KineticRGB.set_RGB_module_colorMix(moduleNum, redOption, grnOption, bluOption)
        KineticRGB.set_RGB_module_to_on(moduleNum)
    
    # Adjust for SRGB
    KineticRGB.set_color0(color0, True)
    KineticRGB.set_color1(color1, True)
    allRGB_normalMode(fade) # Show SRGB colors in normal mode
    time.sleep(delay)
    allRGB_nightMode(fade) # Show SRGB colors in night mode
    time.sleep(delay)
    
    # Don't adjust for SRGB
    allRGB_normalMode(fade) # Show SRGB colors in night mode
    KineticRGB.set_color0(color0, False)
    KineticRGB.set_color1(color1, False)
    time.sleep(delay)
    allRGB_nightMode(fade) # Show SRGB colors in night mode
    time.sleep(delay)
    
    allRGB_off(fade)

def brightness_test(fade, delay):
    allRGB_off(fade)
    KineticRGB.set_color1(0xFFFFFF)
    KineticRGB.set_RGB_module_colorMix(KTD2061_RGBModuleSelect.RGB_MODULE_ALL, 1, 1, 1)
    KineticRGB.set_RGB_module_to_on(KTD2061_RGBModuleSelect.RGB_MODULE_ALL, fadeRate = fade)
    allRGB_normalMode(fade)
    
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



KineticRGB.check_device_status()
allRGB_off(FadeRate.RATE_63MS)
while True:
    print("color mix begin")
    all_color_mixes(FadeRate.RATE_63MS, 2, 127, 127, 127, 255, 255, 255)
    time.sleep(5)
    print("brightness test start")
    brightness_test(FadeRate.RATE_63MS, 1)


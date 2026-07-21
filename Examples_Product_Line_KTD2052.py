"""
#################################################
# README ########################################
#################################################
# KTD2052 Line Example Software
#     by Alexander Huey, Kinetic Technologies
#     Revision 1.00 - March 12th, 2026
# 
# This file contains example QTPY RP2040 code using the 
#   Kinetic RGB driver for the KTD2052 Product Line.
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
from Kinetic_RGB import KTD2052A                                ## Import Product Class

_i2cbus = busio.I2C(board.SCL1,board.SDA1,frequency=100000)     
KineticRGB = KTD2052A(_i2cbus)                                  ## Assign Bus to Class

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
    
def global_reset():
    KineticRGB.global_reset_to_defaults()

def srgb_example(r0, g0, b0, r1, g1, b1):
    color0 = r0 << 16 | g0 << 8 | b0  # create the RGB hexcode
    color1 = r1 << 16 | g1 << 8 | b1  # create the RGB hexcode
    allRGB_off(FadeRate.RATE_125MS)
    KineticRGB.set_RGBX_color(color0, KTD2052_RGBModuleSelect.RGB_MODULE_1, True)  # color 0 with SRGB
    KineticRGB.set_RGBX_color(color0, KTD2052_RGBModuleSelect.RGB_MODULE_2, False) # color 0 without SRGB
    KineticRGB.set_RGBX_color(color1, KTD2052_RGBModuleSelect.RGB_MODULE_3, True)  # color 1 with SRGB
    KineticRGB.set_RGBX_color(color1, KTD2052_RGBModuleSelect.RGB_MODULE_4, False) # color 1 without SRGB
    allRGB_normalMode(FadeRate.RATE_125MS)
    
    time.sleep(2)
    for _ in range(5):
        r0 = min(255, r0 + 10) # show behavior when increasing (max 255)
        g0 = min(255, g0 + 10) # show behavior when increasing (max 255)
        b0 = min(255, b0 + 10) # show behavior when increasing (max 255)
        color0 = r0 << 16 | g0 << 8 | b0
    
        r1 = max(0, r1 - 10) # show behavior when decreasing (min 0)
        g1 = max(0, g1 - 10) # show behavior when decreasing (min 0)
        b1 = max(0, b1 - 10) # show behavior when decreasing (min 0)
        color1 = r1 << 16 | g1 << 8 | b1

        KineticRGB.set_RGBX_color(color0, KTD2052_RGBModuleSelect.RGB_MODULE_1, True)
        KineticRGB.set_RGBX_color(color0, KTD2052_RGBModuleSelect.RGB_MODULE_2, False)
        KineticRGB.set_RGBX_color(color1, KTD2052_RGBModuleSelect.RGB_MODULE_3, True)
        KineticRGB.set_RGBX_color(color1, KTD2052_RGBModuleSelect.RGB_MODULE_4, False)
        time.sleep(1)


def brightness_adjustment_example(fade, delay):
    allRGB_off(FadeRate.RATE_125MS)
    KineticRGB.set_RGBX_color(0xFFFFFF) # default is all LEDs
    
    allRGB_normalMode(fade)
    time.sleep(5)
    for _ in range(5):
        KineticRGB.set_colorX_LED_brightness(RGB_LED_Select.MODULE, KTD2052_RGBModuleSelect.RGB_MODULE_1, 50)  # decrease blue current brightness by 50%
        KineticRGB.set_colorX_LED_brightness(RGB_LED_Select.RED,    KTD2052_RGBModuleSelect.RGB_MODULE_2, 50)  # decrease red current brightness by 50%
        KineticRGB.set_colorX_LED_brightness(RGB_LED_Select.GREEN,  KTD2052_RGBModuleSelect.RGB_MODULE_3, 50)  # decrease green current brightness by 50%
        KineticRGB.set_colorX_LED_brightness(RGB_LED_Select.BLUE,   KTD2052_RGBModuleSelect.RGB_MODULE_4, 50)  # decrease blue current brightness by 50%
        time.sleep(delay)

    for _ in range(5):
        KineticRGB.set_colorX_LED_brightness(RGB_LED_Select.MODULE, KTD2052_RGBModuleSelect.RGB_MODULE_1, 150)  # Restore decreased overall current brightness by 50%
        KineticRGB.set_colorX_LED_brightness(RGB_LED_Select.RED,    KTD2052_RGBModuleSelect.RGB_MODULE_2, 150)  # Restore decreased red current brightness by 50%
        KineticRGB.set_colorX_LED_brightness(RGB_LED_Select.GREEN,  KTD2052_RGBModuleSelect.RGB_MODULE_3, 150)  # Restore decreased green current brightness by 50%
        KineticRGB.set_colorX_LED_brightness(RGB_LED_Select.BLUE,   KTD2052_RGBModuleSelect.RGB_MODULE_4, 150)  # Restore decreased blue current brightness by 50%
        time.sleep(delay)

    allRGB_off(fade)


def pattern_generator_example(cycles, fade1):
    allRGB_off(FadeRate.RATE_125MS)
    KineticRGB.set_RGBX_color(0xFFFFFF)                                                                                  # default is all LEDs
    KineticRGB.pattern_gen_control( patternGenMode  = KTD2052_PatternGenModes.GENERATE_8_PATTERNS,
                                    patternDuration = KTD2052_PatternTimeLen.DURATION_188MS,
                                    patternGenFadeRate = fade1)
    KineticRGB.pattern_slot_fade_selection(0b11111111)                                                                 # use fade1 for all 8 pattern slots
    
    KineticRGB.pattern_configuration_rgb(rgbModule = KTD2052_RGBModuleSelect.RGB_MODULE_1, patternConfig = 0b10000001) # control RGB1 on/off in each patern slot (7 -> 0)
    KineticRGB.pattern_configuration_rgb(rgbModule = KTD2052_RGBModuleSelect.RGB_MODULE_2, patternConfig = 0b01000010) # control RGB2 on/off in each patern slot (7 -> 0)
    KineticRGB.pattern_configuration_rgb(rgbModule = KTD2052_RGBModuleSelect.RGB_MODULE_3, patternConfig = 0b00100100) # control RGB3 on/off in each patern slot (7 -> 0)
    KineticRGB.pattern_configuration_rgb(rgbModule = KTD2052_RGBModuleSelect.RGB_MODULE_4, patternConfig = 0b00011000) # control RGB4 on/off in each patern slot (7 -> 0)
    
    # Alternate way to configure the patterns by slot for visualization/convenience
    # KineticRGB.pattern_configuration_slot(patternSlot = 7, rgb1On = True,  rgb2On = False, rgb3On = False, rgb4On = False) # Config RGB Status for Slot 7
    # KineticRGB.pattern_configuration_slot(patternSlot = 6, rgb1On = False, rgb2On = True,  rgb3On = False, rgb4On = False) # Config RGB Status for Slot 6
    # KineticRGB.pattern_configuration_slot(patternSlot = 5, rgb1On = False, rgb2On = False, rgb3On = True,  rgb4On = False) # Config RGB Status for Slot 5
    # KineticRGB.pattern_configuration_slot(patternSlot = 4, rgb1On = False, rgb2On = False, rgb3On = False, rgb4On = True)  # Config RGB Status for Slot 4
    # KineticRGB.pattern_configuration_slot(patternSlot = 3, rgb1On = False, rgb2On = False, rgb3On = False, rgb4On = True)  # Config RGB Status for Slot 3 
    # KineticRGB.pattern_configuration_slot(patternSlot = 2, rgb1On = False, rgb2On = False, rgb3On = True,  rgb4On = False) # Config RGB Status for Slot 2
    # KineticRGB.pattern_configuration_slot(patternSlot = 1, rgb1On = False, rgb2On = True,  rgb3On = False, rgb4On = False) # Config RGB Status for Slot 1
    # KineticRGB.pattern_configuration_slot(patternSlot = 0, rgb1On = True,  rgb2On = False, rgb3On = False, rgb4On = False) # Config RGB Status for Slot 0
    
    # WDT must be set BEFORE control On -> otherwise cycle count will be off
    KineticRGB.pattern_cycles_WDT_config(cycles) # amount of pattern cycles (255 = continue forever)
    allRGB_normalMode(FadeRate.RATE_125MS)       # sets fade0 (global Fade), which can be selected for use with pattern_slot_fade_selection if desired
    
    
    while(1): # pattern generator will independently run cycles
        time.sleep(5)
        cyclesLeft = KineticRGB.check_pattern_cycles_remaining()
        if cyclesLeft == 0:
            global_reset() # clean regs
            break
        elif cyclesLeft == 40:
            KineticRGB.set_RGBX_color(0x0000FF) # colors can be changed mid cycle




global_reset()
KineticRGB.global_control(  enableMode = EnableMode.MODE_DAY, 
                            brightExtend = 1,
                            coolExtend = CoolExtend_Temp.DEGREES_105C,
                            fadeRate = None
                        )
KineticRGB.check_device_status()
allRGB_normalMode(FadeRate.RATE_125MS)       # sets fade0 (global Fade), which can be selected for use with pattern_slot_fade_selection if desired
allRGB_off(FadeRate.RATE_125MS)
while True:
    print("No Pattern Generatior, SRGB (Standard Red Green Blue) Adjustment Example")
    srgb_example(127, 127, 127, 90, 70, 60)
    time.sleep(5)
    print("No Pattern Generatior, Brightness Adjustment Example")
    brightness_adjustment_example(FadeRate.RATE_63MS, 3)
    time.sleep(5)
    print("Pattern Generator Example")
    pattern_generator_example(50, FadeRate.RATE_63MS)
    time.sleep(5)

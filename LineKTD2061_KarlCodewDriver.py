'''
#################################################
# README ########################################
#################################################

# KTD2061 Line Demo Software for QtPy RP2040 CircuitPython
#     by Alexander Huey, Kinetic Technologies
#     Revision 1.00 - March 12th, 2026
#
# This demo software is based on Karl Volk's 2061 Rev 2.09 Code
# It is fully adapted for the Kinetic_LED.py Circuit Driver
# Refer to Kinetic_LED.py for all definitions for KineticRGB.<FunctionName>
# Additionally, Kinetic_LED.py handles all input validation for function inputs
# For quick modifications, search up "##"
#   All important lines to be changed are marked with said symbol
'''

import busio
import board
import random
import time
# support enumerables
from Kinetic_LED import *
## Product Lines -> Uncomment Desired Product ##
from Kinetic_LED import KTD2061 # i2c addr 0x68
# from Kinetic_LED import KTD2060 # i2c addr 0x6B
# from Kinetic_LED import KTD2059 # i2c addr 0x6A
# from Kinetic_LED import KTD2058 # i2c addr 0x69

_i2cBus = busio.I2C(board.SCL1,board.SDA1,frequency=100000)    # Circuit Python only
KineticRGB = KTD2061(_i2cBus)                                 ## Change this line depending on Product ##
rgbModulesNum_all = 12                                        ## Change this to the number of RGB Modules ##
rgbModulesNum_half = rgbModulesNum_all // 2


'''
#################################################
# Core Functions ################################
#################################################

# Control Register Core Functions
#   The below three functions have 2 versions. 
#       Either change only enable mode & fade rate or customize everything.
#       Suggested to use the enable version only, and run full custom mode once.
# :parm fadeRate: value from 0 - 7. Can refer to FadeRate in Kinetic_LED.py
'''
def global_RGB_module_on_normal(fadeRate):
    KineticRGB.control_all_rgb_modules(KTD2061_EnableMode.MODE_DAY, fadeRate)
    # KineticRGB.control_all_modes(KTD2061_EnableMode.MODE_DAY, 1, CoolExtend_Temp.DEGREES_105C, fadeRate)

def global_RGB_module_on_night(fadeRate):
    KineticRGB.control_all_rgb_modules(KTD2061_EnableMode.MODE_NIGHT, fadeRate)
    # KineticRGB.control_all_modes(KTD2061_EnableMode.MODE_DAY, 1, CoolExtend_Temp.DEGREES_105C, fadeRate)

def global_RGB_module_off(fadeRate):
    KineticRGB.control_all_rgb_modules(KTD2061_EnableMode.MODE_GLOBAL_OFF, fadeRate)
    # KineticRGB.control_all_modes(KTD2061_EnableMode.MODE_GLOBAL_OFF, 1, CoolExtend_Temp.DEGREES_105C, fadeRate)

'''
# Color Palette Setting Registers Core Functions
#   The adjust variable determins if sRGB is used
#     sReg scales the non-linear adjustments based on the color that
#       the human eye sees
# :parm r0/1, g0/1, b0/1: RGB hex values
# :parm adjust: Determines if sReg scaling is used
'''
def set_color0(r0, g0, b0, adjust = True):
    color0 = (r0 << 16) | (g0 << 8) | b0
    KineticRGB.set_color0(color0, adjust)

def set_color1(r1, g1, b1, adjust = True):
    color1 = (r1 << 16) | (g1 << 8) | b1
    KineticRGB.set_color1(color1, adjust)

def set_random_palette():
    r0 = random.randint(0, 0xFF)
    g0 = random.randint(0, 0xFF)
    b0 = random.randint(0, 0xFF)
    r1 = random.randint(0, 0xFF)
    g1 = random.randint(0, 0xFF)
    b1 = random.randint(0, 0xFF)
    set_color0(r0, g0, b0)
    set_color1(r1, g1, b1)

'''
# RGB Color Selection Registers Core Functions
#   The KTD2061 Line has 6 selection Regs that control 2 RGB modules each
#       The below functions handles the abstraction to handle them individually or all at once
# :parm moduleSel: 1 to 13, with 13 being ALL modules (Refer to KTD2061_RGBModuleSelect)
# :parm rColorSel, gColorSel, bColorSel: 0 or 1, deciding whether color0 or color1 is used
# :parm on: True/False, Determines if RGB Module is turned on. 
'''
def set_module_full_config(moduleSel, on, rColorSel, gColorSel, bColorSel):
    KineticRGB.set_RGB_module_color_sel(moduleSel, rColorSel, gColorSel, bColorSel)
    if on: KineticRGB.set_RGB_module_to_on(moduleSel)
    else: KineticRGB.set_RGB_module_to_off(moduleSel)

def set_module_color_config (moduleSel, rColorSel, gColorSel, bColorSel):
    KineticRGB.set_RGB_module_color_sel(moduleSel, rColorSel, gColorSel, bColorSel)
    
# Common Usage Functions 
def set_all_modules_to_color0():
    KineticRGB.set_RGB_module_colors(KTD2061_RGBModuleSelect.RGB_MODULE_ALL, 0, 0, 0)

def set_all_modules_to_color1():
    KineticRGB.set_RGB_module_colors(KTD2061_RGBModuleSelect.RGB_MODULE_ALL, 1, 1, 1)

def set_all_modules_to_off():
    KineticRGB.set_RGB_module_to_off(KTD2061_RGBModuleSelect.RGB_MODULE_ALL)

def set_module_to_color0(moduleSel):
    KineticRGB.set_RGB_module_colors(moduleSel, 0, 0, 0)

def set_module_to_color1(moduleSel):
    KineticRGB.set_RGB_module_colors(moduleSel, 1, 1, 1)

def set_module_to_off(moduleSel):
    KineticRGB.set_RGB_module_to_off(moduleSel)


def set_module_to_on(moduleSel):
    KineticRGB.set_RGB_module_to_on(moduleSel)

# These functions control two at once, since the 6 selection Regs (0x09 - 0x0E) control pairs
def set_two_modules_config(module1Num, module1_config, module2Num, module2_config):
    mod1On = (module1_config >> 3) & 0x01
    mod1RColorOptionSel = (module1_config >> 2) & 0x01
    mod1GColorOptionSel = (module1_config >> 1) & 0x01
    mod1BColorOptionSel = (module1_config >> 0) & 0x01
    set_module_full_config(module1Num, mod1On, mod1RColorOptionSel, mod1GColorOptionSel, mod1BColorOptionSel)
    
    mod2On = (module2_config >> 3) & 0x01
    mod2RColorOptionSel = (module2_config >> 2) & 0x01
    mod2GColorOptionSel = (module2_config >> 1) & 0x01
    mod2BColorOptionSel = (module2_config >> 0) & 0x01
    set_module_full_config(module2Num, mod2On, mod2RColorOptionSel, mod2GColorOptionSel, mod2BColorOptionSel)

# Uses above functions
def set_module_to_off_and_clear(moduleSel):
    set_module_to_off(moduleSel)
    set_module_to_color0(moduleSel)

def set_all_modules_custom( modA1_config, modA2_config, modA3_config, modA4_config, modB1_config, modB2_config,
                            modB3_config, modB4_config, modC1_config, modC2_config, modC3_config, modC4_config):
    
    configurations = [  modA1_config, modA2_config, modA3_config, modA4_config, modB1_config, modB2_config,
                        modB3_config, modB4_config, modC1_config, modC2_config, modC3_config, modC4_config]
    modNum = 1
    for modConfig in configurations:
        modOn   = (modConfig >> 3) & 0x01
        rOption = (modConfig >> 2) & 0x01
        gOption = (modConfig >> 1) & 0x01
        bOption = (modConfig >> 0) & 0x01
        
        set_module_full_config(modNum, modOn, rOption, gOption, bOption)
        modNum += 1



'''
#################################################
# Library Functions #############################
#################################################
'''
'''# Utility Library Functions'''
def chip_setup_and_status_check():
    KineticRGB.control_reset_device_to_defaults()
    #  Defaults:    enableMode = KTD2061_EnableMode.MODE_DAY,
    #               brightExtend = 1,
    #               coolExtend   = CoolExtend_Temp.DEGREES_105C,
    #               fadeRate     = FadeRate.RATE_500MS,):
    KineticRGB.control_all_modes()
    time.sleep(1)
    set_color0(0x01, 0x01, 0x01, False) # all dark white to detect open-LED with BE_STAT bit
    set_all_modules_to_color0()
    global_RGB_module_on_normal(FadeRate.RATE_125MS)
    time.sleep(1)
    idReg, monitorReg = KineticRGB.check_device_status()
    print("")
    print(f"ID register = {idReg}")
    print("     <101 = Kinetic; 00100 = KTD2061 family>")
    print(f"Monitor register = {monitorReg}")
    print("     <11 = mass production; 0000 = good, 1xxx = SC, x1xx = BE, xx1x = CE, xxx1 = UV/OT>")
    print("         SC = 1 and BE = 1 indicate short-circuit and open-LED faults.")
    print("")
    global_RGB_module_on_normal(FadeRate.RATE_4000MS)
    set_color0(0xFF, 0xFF, 0xFF)   # all bright white for visual confirmation
    time.sleep(5)
    global_RGB_module_off(FadeRate.RATE_125MS)

def util_ghost_test(fadeRate, delay):
    # Ghosting Test Library Function
    # Checks if any LEDs have more ghosting than acceptable.
    # Steps almost blue from RGB to RGB, one at a time.
    global_RGB_module_off(FadeRate.RATE_4000MS)
    set_color0(0x00, 0x00, 0x00)  # color0 = black (off)
    set_color1(0x00, 0x3F, 0xFF)  # color1 = blue (slightly pastel)
    set_all_modules_to_off()
    global_RGB_module_on_normal(fadeRate)
    
    # Loop through each module and show color1 option before turning off
    for rgbModule in range(1, rgbModulesNum_all + 1):
        set_module_full_config(rgbModule, True, 1, 1, 1)
        time.sleep(delay)
        set_module_to_off(rgbModule)
        time.sleep(delay)
    
    # Change color1 before doing it again
    set_color1(0x00, 0xFF, 0x3F)  # color1 = green (slightly pastel)
    for rgbModule in range(1, rgbModulesNum_all + 1):
        set_module_full_config(rgbModule, True, 1, 1, 1)
        time.sleep(delay)
        set_module_to_off(rgbModule)
        time.sleep(delay)
    
    global_RGB_module_off(fadeRate)

def util_color_palette(fadeRate, delay):
    # Color Palette Library Function
    # Displays color0 on A1-3, color1 on C2-4, and rest of palette on A4-C1
    # Adjust color 0 and color 1 to see different palettes
    global_RGB_module_off(FadeRate.RATE_4000MS)
    set_color0(0x3F, 0x3F, 0x3F)  # color0 = super dim white, adjust for other palettes
    set_color1(0xFF, 0xFF, 0xFF)  # color1 = white, adjust for other palettes
    
    # config[3] = Enable, config[2] = rOption, config[1] = gOption, config[0] = bOption
    set_all_modules_custom( 0b1000, 0b1000, 0b1000, 0b1001, # A1-A4 Config
                            0b1010, 0b1011, 0b1100, 0b1101, # B1-B4 Config
                            0b1110, 0b1111, 0b1111, 0b1111) # C1-C4 Config
    
    # now show the colors we set
    global_RGB_module_on_normal(fadeRate)
    time.sleep(delay)

'''# Breathing Library Functions'''
def breathe(cycles, fadeOn, timeOn, fadeOff, timeOff):
    # Breathe Library Function
    # Uses global_on and global_off for simplest form of breathing
    # Breathes any combination of color pre-settings and pre-selections
    for _ in range(cycles):
        global_RGB_module_on_normal(fadeOn)
        time.sleep(timeOn)
        global_RGB_module_off(fadeOff)
        time.sleep(timeOff)

def breathe_2colors(cycles, fadeUp, timeUp, fadeDn, timeDn):
    # Breathe Two Colors Library Function
    # Breathes cycling between pre-set color0 and pre-set color1
    global_RGB_module_off(FadeRate.RATE_4000MS)
    for _ in range(cycles):
        set_all_modules_to_color0()
        global_RGB_module_on_normal(fadeUp)
        time.sleep(timeUp)
        global_RGB_module_off(FadeRate.RATE_4000MS)
        set_all_modules_to_color1()
        global_RGB_module_on_normal(fadeDn)
        time.sleep(timeDn)
        global_RGB_module_off(FadeRate.RATE_4000MS)

def breathe_logscale(cycles, fade, rHex, gHex, bHex):
    # Breathe Log-Scale Library Function
    # The fade rate sets the on/off timing automatically.
    # There are 16 steps to ramp up; the sRGB lists & fade engines smooth it out.
    # There is only 1 big step to ramp down to zero; exponential ramp down is already log.
    # If using multiple chips with independent internal clocks, the long fades might not reach
    # zero simultaneously, so first ramp down to 1/16th in 4.5 fade time-constants.  Then ramp
    # down to zero in 1 additional fade time-constant.  This synchronizes the landing at zero current.

    # Corresponding fade delay to FadeRate Class
    fade_list = [0.031, 0.063, 0.125, 0.25, 0.5, 1.0, 2.0, 4.0]
    
    global_RGB_module_off(FadeRate.RATE_4000MS)
    set_color0(0, 0, 0)                     # color0 = black (off)
    set_all_modules_to_color0()
    stepDelay = 0.25 * fade_list[fade]      # adjust delay as 0.25x fade-rate time-constant
    for _ in range(cycles):
        global_RGB_module_on_normal(fade)
        for step in range(1, 17):           # 16 steps fading up
            r0 = round(rHex * (step/16))
            g0 = round(gHex * (step/16))
            b0 = round(bHex * (step/16))
            set_color0(r0, g0, b0)
            time.sleep(stepDelay)
        time.sleep(fade_list[fade])
        set_color0(0x00, 0x00, 0x00)        # Reset color 0                
        time.sleep(5*fade_list[fade])

'''# Chasing Library Functions'''
def chase_up(cycles, fade, delay, startModuleNum, stopModuleNum):
    global_RGB_module_on_normal(fade)
    for _ in range(cycles):
        for rgbModule in range(startModuleNum, stopModuleNum, 2):
            set_two_modules_config(rgbModule, 0b1000, rgbModule + 1, 0b0000)
            time.sleep(delay)
            set_module_color_config(rgbModule, 1, 1, 1)
            set_module_to_on(rgbModule + 1)
            time.sleep(delay)
            set_module_color_config(rgbModule + 1, 1, 1, 1)

def chase_down(cycles, fade, delay, startModuleNum, stopModuleNum):
    global_RGB_module_on_normal(fade)
    for _ in range(cycles):
        for rgbModule in range(startModuleNum, stopModuleNum, -2):
            set_two_modules_config(rgbModule, 0b1000, rgbModule - 1, 0b0000)
            time.sleep(delay)
            set_module_color_config(rgbModule, 1, 1, 1)
            set_module_to_on(rgbModule - 1)
            time.sleep(delay)
            set_module_color_config(rgbModule - 1, 1, 1, 1)

def chase_1up(cycles, fade, delay):
    # Chase One Up Library Function
    # 1xRGB chases in upward direction of registers
    # Color0 is chasing foreground; color1 is background
    chase_up(cycles, fade, delay, 1, rgbModulesNum_all + 1)

def chase_1down(cycles, fade, delay):
    # Chase One Down Library Function
    # 1xRGB chases in downward direction of registers
    # Color0 is chasing foreground; color1 is background
    chase_down(cycles, fade, delay, rgbModulesNum_all, 0)

def chase_1to2up(fade, delay):
    # Chase One to Two Up Library Function
    # 1xRGB chases in upward direction of registers to halfway
    # Color0 is chasing foreground; color1 is background
    chase_up(1, fade, delay, 1, rgbModulesNum_half + 1)

def chase_1to2down(fade, delay):
    # Chase One to Two Down Library Function
    # 1xRGB chases in downward direction of registers to halfway
    # Color0 is chasing foreground; color1 is background
    chase_down(1, fade, delay, rgbModulesNum_all, rgbModulesNum_half - 1)

def chase_2to1up(fade, delay):
    # Chase Two to One Up Library Function
    # 1xRGB chases in upward direction of registers from halfway to top
    # Color0 is chasing foreground; color1 is background
    chase_up(1, fade, delay, rgbModulesNum_half, rgbModulesNum_all + 1)

def chase_2to1down(fade, delay):
    # Chase One to Two Down Library Function
    # 1xRGB chases in downward direction of registers to halfway to bottom
    # Color0 is chasing foreground; color1 is background
    chase_down(1, fade, delay, rgbModulesNum_half, 0)

def chase_2up(cycles, fade, delay):
    # Chase Two Up Library Function
    # 2xRGBs chase at 180 degrees in upward direction of registers
    # Color0 is chasing foreground; color1 is background
    chase_up(cycles * 2, fade, delay, 1, )
    global_RGB_module_on_normal(fade)
    for _ in range(cycles * 2):
        for bottomHalfModuleNum in range(1, rgbModulesNum_half + 1, 2):
            topHalfModuleNum = bottomHalfModuleNum + rgbModulesNum_half
            
            set_two_modules_config( bottomHalfModuleNum,     0b1000, 
                                    bottomHalfModuleNum + 1, 0b0000)
            set_two_modules_config( topHalfModuleNum,     0b1000, 
                                    topHalfModuleNum + 1, 0b0000)
            time.sleep(delay)
            
            set_module_color_config(bottomHalfModuleNum, 1, 1, 1)
            set_module_to_on(bottomHalfModuleNum + 1)
            set_module_color_config(topHalfModuleNum, 1, 1, 1)
            set_module_to_on(topHalfModuleNum + 1)
            time.sleep(delay)
            
            set_module_color_config(bottomHalfModuleNum + 1, 1, 1, 1)
            set_module_color_config(topHalfModuleNum + 1, 1, 1, 1)

def chase_2down(cycles, fade, delay):
    # Chase Two Down Library Function
    # 2xRGBs chase at 180 degrees in downward direction of registers
    # Color0 is chasing foreground; color1 is background
    global_RGB_module_on_normal(fade)
    for _ in range(cycles * 2):
        for bottomHalfModuleNum in range(rgbModulesNum_half, 0, -2):
            topHalfModuleNum = bottomHalfModuleNum + rgbModulesNum_half
            
            set_two_modules_config( bottomHalfModuleNum,     0b1000, 
                                    bottomHalfModuleNum - 1, 0b0000)
            set_two_modules_config( topHalfModuleNum,     0b1000, 
                                    topHalfModuleNum - 1, 0b0000)
            time.sleep(delay)

            set_module_color_config(bottomHalfModuleNum, 1, 1, 1)
            set_module_to_on(bottomHalfModuleNum - 1)
            set_module_color_config(topHalfModuleNum, 1, 1, 1)
            set_module_to_on(topHalfModuleNum - 1)
            time.sleep(delay)
            
            set_module_color_config(bottomHalfModuleNum - 1, 1, 1, 1)
            set_module_color_config(topHalfModuleNum - 1, 1, 1, 1)

def chase_2colors_up(cycles, fade, delay):
    # Chase Two Colors Up Library Function
    # 2xRGBs chase at 180 degrees in upward direction of registers
    # Color0 for RGB that starts at 0 degrees; color1 for RGB that starts at 180 degrees
    # Background color is off (black)
    global_RGB_module_on_normal(fade)
    for _ in range(cycles):
        for bottomHalfModuleNum in range(1, rgbModulesNum_half + 1, 2):
            topHalfModuleNum = bottomHalfModuleNum + rgbModulesNum_half
            
            set_two_modules_config( bottomHalfModuleNum,     0b1000, 
                                    bottomHalfModuleNum + 1, 0b0000)
            set_two_modules_config( topHalfModuleNum,     0b1111, 
                                    topHalfModuleNum + 1, 0b0111)
            time.sleep(delay)
            
            set_module_to_off(bottomHalfModuleNum)
            set_module_to_off(topHalfModuleNum)
            set_module_to_on(bottomHalfModuleNum + 1)
            set_module_to_on(topHalfModuleNum + 1)
            time.sleep(delay)
            
            set_module_to_off(bottomHalfModuleNum + 1)
            set_module_to_off(topHalfModuleNum + 1)
        
        # Reverse the pattern so it goes the other direction
        for bottomHalfModuleNum in range(1, rgbModulesNum_half + 1, 2):
            topHalfModuleNum = bottomHalfModuleNum + rgbModulesNum_half
            
            set_two_modules_config( bottomHalfModuleNum,     0b1111, 
                                    bottomHalfModuleNum + 1, 0b0111)
            set_two_modules_config( topHalfModuleNum,     0b1000, 
                                    topHalfModuleNum + 1, 0b0000)
            time.sleep(delay)
            
            set_module_to_off(bottomHalfModuleNum)
            set_module_to_off(topHalfModuleNum)
            set_module_to_on(bottomHalfModuleNum + 1)
            set_module_to_on(topHalfModuleNum + 1)
            time.sleep(delay)
            
            set_module_to_off(bottomHalfModuleNum + 1)
            set_module_to_off(topHalfModuleNum + 1)

def chase_2colors_down(cycles, fade, delay):
    # Chase Two Colors Down Library Function
    # 2xRGBs chase at 180 degrees in downward direction of registers
    # Color0 for RGB that starts at 360 degrees; color1 for RGB that starts at 180 degrees
    # Background color is off (black)
    global_RGB_module_on_normal(fade)
    for _ in range(cycles):
        for bottomHalfModuleNum in range(rgbModulesNum_half, 0, -2):
            topHalfModuleNum = bottomHalfModuleNum + rgbModulesNum_half
            
            set_two_modules_config( bottomHalfModuleNum,     0b1111, 
                                    bottomHalfModuleNum - 1, 0b0111)
            set_two_modules_config( topHalfModuleNum,     0b1000, 
                                    topHalfModuleNum - 1, 0b0000)
            time.sleep(delay)

            set_module_to_off(bottomHalfModuleNum)
            set_module_to_off(topHalfModuleNum)
            set_module_to_on(bottomHalfModuleNum - 1)
            set_module_to_on(topHalfModuleNum - 1)
            time.sleep(delay)
            
            set_module_to_off(bottomHalfModuleNum - 1)
            set_module_to_off(topHalfModuleNum - 1)
        
        # Reverse the pattern so it goes the other direction
        for bottomHalfModuleNum in range(rgbModulesNum_half, 0, -2):
            topHalfModuleNum = bottomHalfModuleNum + rgbModulesNum_half
            
            set_two_modules_config( bottomHalfModuleNum,     0b1000, 
                                    bottomHalfModuleNum - 1, 0b0000)
            set_two_modules_config( topHalfModuleNum,     0b1111, 
                                    topHalfModuleNum - 1, 0b0111)
            time.sleep(delay)

            set_module_to_off(bottomHalfModuleNum)
            set_module_to_off(topHalfModuleNum)
            set_module_to_on(bottomHalfModuleNum - 1)
            set_module_to_on(topHalfModuleNum - 1)
            time.sleep(delay)
            
            set_module_to_off(bottomHalfModuleNum - 1)
            set_module_to_off(topHalfModuleNum - 1)

def chase_2in(cycles, fade, delay):
    # Chase Two In Library Function
    # 2xRGBs chase from ends of registers inwards to middle of registers
    # Color0 is chasing foreground; color1 is background
    global_RGB_module_on_normal(fade)
    for _ in range(cycles):
        for bottomHalfModuleNum in range(1, rgbModulesNum_half + 1, 2):
            # sets the top half module pair 
            ## (bottom: 1, top: 11), (bottom: 3, top: 9), etc
            topHalfDownModuleNum = rgbModulesNum_all - bottomHalfModuleNum
            
            set_two_modules_config( bottomHalfModuleNum,     0b1000, 
                                    bottomHalfModuleNum + 1, 0b0000)
            set_two_modules_config( topHalfDownModuleNum,     0b0000, 
                                    topHalfDownModuleNum + 1, 0b1000)
            time.sleep(delay)
            
            set_module_color_config(bottomHalfModuleNum, 1, 1, 1)
            set_module_to_on(bottomHalfModuleNum + 1)
            set_module_to_on(topHalfDownModuleNum)
            set_module_color_config(topHalfDownModuleNum + 1, 1, 1, 1)
            time.sleep(delay)

            set_module_color_config(bottomHalfModuleNum + 1, 1, 1, 1)
            set_module_color_config(topHalfDownModuleNum, 1, 1, 1)

def chase_2out(cycles, fade, delay):
    # Chase Two Out Library Function
    # 2xRGBs chase from middle of registers outwards to ends of registers
    # Color0 is chasing foreground; color1 is background
    global_RGB_module_on_normal(fade)
    for _ in range(cycles):
        for bottomHalfDownModuleNum in range(rgbModulesNum_half, 0, -2):
            topHalfModuleNum = (rgbModulesNum_all - bottomHalfDownModuleNum) + 1
            
            set_two_modules_config( bottomHalfDownModuleNum,     0b1000, 
                                    bottomHalfDownModuleNum - 1, 0b0000)
            set_two_modules_config( topHalfModuleNum,     0b1000, 
                                    topHalfModuleNum + 1, 0b0000)
            time.sleep(delay)

            set_module_color_config(bottomHalfDownModuleNum, 1, 1, 1)
            set_module_to_on(bottomHalfDownModuleNum - 1)
            set_module_color_config(topHalfModuleNum, 1, 1, 1)
            set_module_to_on(topHalfModuleNum + 1)
            time.sleep(delay)

            set_module_color_config(bottomHalfDownModuleNum - 1, 1, 1, 1)
            set_module_color_config(topHalfModuleNum + 1, 1, 1, 1)

'''
# Flowing Library Functions
# No "cycles" because they would just write same color on top of themself
'''
def flow_up(fade, delay, colorOption):
    # Flow Up Library Function
    # Matrix water flow in upward direction of registers
    # Choose color=0 (color0) or color=1 (color1) as flowing foreground
    global_RGB_module_on_normal(fade)
    if colorOption == 0:
        waterConfig = 0b1111
        foregroundFlowConfig = 0b1000
    elif colorOption == 1:
        waterConfig = 0b1000
        foregroundFlowConfig = 0b1111
    else:
        raise ValueError("Invalid colorOption. Choose 0 or 1.")
    
    for modNum in range(1, rgbModulesNum_all + 1, 2):
        set_two_modules_config(modNum, foregroundFlowConfig, modNum + 1, waterConfig)
        time.sleep(delay)
        set_two_modules_config(modNum, foregroundFlowConfig, modNum + 1, foregroundFlowConfig)
        time.sleep(delay)

def flow_down(fade, delay, colorOption):
    # Flow Down Library Function
    # Matrix water flow in downward direction of registers
    # Choose color=0 (color0) or color=1 (color1) as flowing foreground
    global_RGB_module_on_normal(fade)
    if colorOption == 0:
        waterConfig = 0b1111
        foregroundFlowConfig = 0b1000
    elif colorOption == 1:
        waterConfig = 0b1000
        foregroundFlowConfig = 0b1111
    else:
        raise ValueError("Invalid colorOption. Choose 0 or 1.")
    
    for modNum in range(rgbModulesNum_all, 0, -2):
        set_two_modules_config(modNum, waterConfig, modNum - 1, foregroundFlowConfig)
        time.sleep(delay)
        set_two_modules_config(modNum, foregroundFlowConfig, modNum - 1, foregroundFlowConfig)
        time.sleep(delay)

def flow_2in(fade, delay, colorOption):
    # Flow Two In Library Function
    # 2xRGBs flow from ends of registers inwards to middle of registers
    # Choose color=0 (color0) or color=1 (color1) as flowing foreground
    
    global_RGB_module_on_normal(fade)
    if colorOption == 0:
        waterConfig = 0b1111
        foregroundFlowConfig = 0b1000
    elif colorOption == 1:
        waterConfig = 0b1000
        foregroundFlowConfig = 0b1111
    else:
        raise ValueError("Invalid colorOption. Choose 0 or 1.")
    
    for bottomHalfUpModNum in range(1, rgbModulesNum_half + 1, 2):
        topHalfDownModNum = (rgbModulesNum_all - bottomHalfUpModNum) + 1

        set_two_modules_config(bottomHalfUpModNum, foregroundFlowConfig, bottomHalfUpModNum + 1, waterConfig)
        set_two_modules_config(topHalfDownModNum, waterConfig, topHalfDownModNum - 1, foregroundFlowConfig)
        time.sleep(delay)
        set_two_modules_config(bottomHalfUpModNum, foregroundFlowConfig, bottomHalfUpModNum + 1, waterConfig)
        set_two_modules_config(topHalfDownModNum, foregroundFlowConfig, topHalfDownModNum - 1, foregroundFlowConfig)
        time.sleep(delay)






    if color == 0:  # if color=0,...
        for i in range(rgbModulesNum_half):
            j = rgbModulesNum_all - 1 - i
            set_two_modules_config(i, 0x8F, 0)
            set_two_modules_config(i, 0x88, 0)
            set_two_modules_config(j, 0xF8, delay)
            set_two_modules_config(j, 0x88, delay)
    elif color == 1:  # if color=1,...
        for i in range(rgbModulesNum_half):
            j = rgbModulesNum_all - 1 - i
            set_two_modules_config(i, 0xF8, 0)
            set_two_modules_config(j, 0x8F, delay)
            set_two_modules_config(i, 0xFF, 0)
            set_two_modules_config(j, 0xFF, delay)

def flow_2out(fade, delay, color):
    # Flow Two Out Library Function
    # 2xRGBs flow from middle of registers outwards to ends of registers
    # Choose color=0 (color0) or color=1 (color1) as flowing foreground
    global_RGB_module_on_normal(fade)
    if color == 0:  # if color=0,...
        for i in range(rgbModulesNum_half - 1, -1, -1):
            j = rgbModulesNum_all - 1 - i
            set_two_modules_config(i, 0xF8, 0)
            set_two_modules_config(j, 0x8F, delay)
            set_two_modules_config(i, 0x88, 0)
            set_two_modules_config(j, 0x88, delay)
    elif color == 1:  # if color=1,...
        for i in range(rgbModulesNum_half - 1, -1, -1):
            j = rgbModulesNum_all - 1 - i
            set_two_modules_config(i, 0x8F, 0)
            set_two_modules_config(j, 0xF8, delay)
            set_two_modules_config(i, 0xFF, 0)
            set_two_modules_config(j, 0xFF, delay)

'''
# Stacking Library Functions
# No "cycles" because they would just write same color on top of themself
'''
def stack_up(fade, delay, color):
    # Stack Up Library Function
    # Stacks in upward direction of registers
    # Choose color=0 (color0) or color=1 (color1) as stacking foreground
    global_RGB_module_on_normal(fade)
    if color == 0:  # if color=0,...
        for i in range(rgbModulesNum_all):
            for j in range(rgbModulesNum_all - i - 1):
                set_two_modules_config(j, 0x8F, delay)
                set_two_modules_config(j, 0xF8, delay)
                set_two_modules_config(j, 0xFF, 0)
            set_two_modules_config(rgbModulesNum_all - i - 1, 0x8F, delay)
            set_two_modules_config(rgbModulesNum_all - i - 1, 0xF8, delay)
            for j in range(rgbModulesNum_all - i - 1):
                set_two_modules_config(j, 0x8F, delay)
                set_two_modules_config(j, 0xF8, delay)
                set_two_modules_config(j, 0xFF, 0)
            set_two_modules_config(rgbModulesNum_all - i - 1, 0x88, delay)
    elif color == 1:  # if color=1,...
        for i in range(rgbModulesNum_all):
            for j in range(rgbModulesNum_all - i - 1):
                set_two_modules_config(j, 0xF8, delay)
                set_two_modules_config(j, 0x8F, delay)
                set_two_modules_config(j, 0x88, 0)
            set_two_modules_config(rgbModulesNum_all - i - 1, 0xF8, delay)
            set_two_modules_config(rgbModulesNum_all - i - 1, 0x8F, delay)
            for j in range(rgbModulesNum_all - i - 1):
                set_two_modules_config(j, 0xF8, delay)
                set_two_modules_config(j, 0x8F, delay)
                set_two_modules_config(j, 0x88, 0)
            set_two_modules_config(rgbModulesNum_all - i - 1, 0xFF, delay)

def stack_down(fade, delay, color):
    # Stack Down Library Function
    # Stacks in downward direction of registers
    # Choose color=0 (color0) or color=1 (color1) as stacking foreground
    global_RGB_module_on_normal(fade)
    if color == 0:  # if color=0,...
        for i in range(rgbModulesNum_all):
            for j in range(rgbModulesNum_all - 1, i, -1):
                set_two_modules_config(j, 0xF8, delay)
                set_two_modules_config(j, 0x8F, delay)
                set_two_modules_config(j, 0xFF, 0)
            set_two_modules_config(i, 0xF8, delay)
            set_two_modules_config(i, 0x8F, delay)
            for j in range(rgbModulesNum_all - 1, i, -1):
                set_two_modules_config(j, 0xF8, delay)
                set_two_modules_config(j, 0x8F, delay)
                set_two_modules_config(j, 0xFF, 0)
            set_two_modules_config(i, 0x88, delay)
    elif color == 1:  # if color=1,...
        for i in range(rgbModulesNum_all):
            for j in range(rgbModulesNum_all - 1, i, -1):
                set_two_modules_config(j, 0x8F, delay)
                set_two_modules_config(j, 0xF8, delay)
                set_two_modules_config(j, 0x88, 0)
            set_two_modules_config(i, 0x8F, delay)
            set_two_modules_config(i, 0xF8, delay)
            for j in range(rgbModulesNum_all - 1, i, -1):
                set_two_modules_config(j, 0x8F, delay)
                set_two_modules_config(j, 0xF8, delay)
                set_two_modules_config(j, 0x88, 0)
            set_two_modules_config(i, 0xFF, delay)

# Rainbow Library Functions

def twelve_color_rainbow(cycles, delay, fade):
    # Twelve Color Rainbow Function
    # Makes a rainbow with 12 independent colors using fade engines.
    # RGBs are on at 50% duty, so 1/2 brightness maximum.
    global_RGB_module_off(FadeRate.RATE_4000MS)
    set_color0(0, 0, 0)  # color0 = black (off)
    set_all_modules_to_off()
    global_RGB_module_on_normal(fade)
    for i in range(cycles):
        set_color1(255, 255, 255)  # color1 = white
        set_all_modules_color_configs(0xCC, 0xEA, 0xAA, 0xB9, 0x99, 0xDC, delay/2)
        set_all_modules_to_off()
        set_color1(127, 127, 127)  # color1 = grey
        set_all_modules_color_configs(0x8A, 0x8C, 0x89, 0x8A, 0x8C, 0x89, delay/2)
        set_all_modules_to_off()

def twelve_colors(cycles, delay, fade):
    # Twelve Colors Function
    # Enables display of any 12 simultaneous colors.
    # Colors are set 2 RGBs at a time and held by fade engines;
    # therefore, when smoothed, they are 1/6th of full brightness.
    # In the below example, the twelve colors form a 12-color rainbow.
    global_RGB_module_off(FadeRate.RATE_4000MS)
    set_all_modules_to_off()
    global_RGB_module_on_normal(fade)
    for i in range(cycles):
        set_color0(255, 0, 0)  # red
        set_color1(255, 127, 0)  # orange
        set_all_modules_color_configs(0x8F, 0x00, 0x00, 0x00, 0x00, 0x00, delay/6)
        set_all_modules_to_off()
        set_color0(255, 255, 0)  # yellow
        set_color1(127, 255, 0)  # chartreuse
        set_all_modules_color_configs(0x00, 0x8F, 0x00, 0x00, 0x00, 0x00, delay/6)
        set_all_modules_to_off()
        set_color0(0, 255, 0)  # green
        set_color1(0, 255, 127)  # green-cyan
        set_all_modules_color_configs(0x00, 0x00, 0x8F, 0x00, 0x00, 0x00, delay/6)
        set_all_modules_to_off()
        set_color0(0, 255, 255)  # cyan
        set_color1(0, 127, 255)  # azure
        set_all_modules_color_configs(0x00, 0x00, 0x00, 0x8F, 0x00, 0x00, delay/6)
        set_all_modules_to_off()
        set_color0(0, 0, 255)  # blue
        set_color1(127, 0, 255)  # violet
        set_all_modules_color_configs(0x00, 0x00, 0x00, 0x00, 0x8F, 0x00, delay/6)
        set_all_modules_to_off()
        set_color0(255, 0, 255)  # magenta
        set_color1(255, 0, 127)  # red-magenta
        set_all_modules_color_configs(0x00, 0x00, 0x00, 0x00, 0x00, 0x8F, delay/6)
        set_all_modules_to_off()

def chasing_rainbow():
    # Chasing Rainbow Function
    # Execute the twelve_colors function, and then ramp the fade rate down and up to reveal chasing.
    for fade in range(7, -1, -1):
        twelve_colors(1, 1, fade)
    for fade in range(0, 8):
        twelve_colors(1, 1, fade)

def rainbow_swirl(cycles, delay, fade):
    # Rainbow Swirl Function
    # Rotates Red, Green, and Blue, but fade-engine blends to show 12 rainbow colors.
    global_RGB_module_off(FadeRate.RATE_4000MS)
    set_color0(0, 0, 0)  # color0 = black (off)
    set_color1(255, 255, 255)  # color1 = white
    global_RGB_module_on_normal(fade)
    for i in range(cycles):
        set_all_modules_color_configs(0xCC, 0xCC, 0xAA, 0xAA, 0x99, 0x99, delay)
        set_all_modules_color_configs(0x9C, 0xCC, 0xCA, 0xAA, 0xA9, 0x99, delay)
        set_all_modules_color_configs(0x99, 0xCC, 0xCC, 0xAA, 0xAA, 0x99, delay)
        set_all_modules_color_configs(0x99, 0x9C, 0xCC, 0xCA, 0xAA, 0xA9, delay)
        set_all_modules_color_configs(0x99, 0x99, 0xCC, 0xCC, 0xAA, 0xAA, delay)
        set_all_modules_color_configs(0xA9, 0x99, 0x9C, 0xCC, 0xCA, 0xAA, delay)
        set_all_modules_color_configs(0xAA, 0x99, 0x99, 0xCC, 0xCC, 0xAA, delay)
        set_all_modules_color_configs(0xAA, 0xA9, 0x99, 0x9C, 0xCC, 0xCA, delay)
        set_all_modules_color_configs(0xAA, 0xAA, 0x99, 0x99, 0xCC, 0xCC, delay)
        set_all_modules_color_configs(0xCA, 0xAA, 0xA9, 0x99, 0x9C, 0xCC, delay)
        set_all_modules_color_configs(0xCC, 0xAA, 0xAA, 0x99, 0x99, 0xCC, delay)
        set_all_modules_color_configs(0xCC, 0xCA, 0xAA, 0xA9, 0x99, 0x9C, delay)
    global_RGB_module_off(3)
    time.sleep(5*0.25)  # delay of 5 time-constants

# Random Library Functions

def randomizer(cycles, fade, delay, mode):
    # Randomizer Library Function
    # Randomly shifts color palette
    # Randomly shifts on/off and color selection of RGBs
    # mode=1 for single RGB effect, mode=2 for many RGB effect, mode=3 for all RGB effect
    global_RGB_module_on_normal(fade)
    for i in range(cycles):
        reg = random.randint(0x03, 0x08)  # random color register
        color = random.randint(0, 255)  # random color setting
        if reg == 0x03: set_color0(color, 0, 0)
        elif reg == 0x06: set_color1(color, 0, 0) 
        elif reg == 0x04: set_color0(0, color, 0)
        elif reg == 0x07: set_color1(0, color, 0) 
        elif reg == 0x05: set_color0(0, 0, color) 
        elif reg == 0x08: set_color1(0, 0, color) 
        reg = random.randint(0, rgbModulesNum_all - 1)  # random selection register
        if mode == 1:
            sel_data = random.randint(8, 15)  # random selection data
            offset_list = [1, 16]
            offset = offset_list[random.randint(0, 1)]
            set_two_modules_then_reset(reg, sel_data*offset, delay)
        if mode == 2:
            sel_data = random.randint(0, 255)  # random selection data
            set_two_modules_config(reg, sel_data, delay)
        if mode == 3:
            sel_data = 16*random.randint(8, 15) + random.randint(8, 15)
            set_two_modules_config(reg, sel_data, delay)

#################################################
# Specific Demo Patterns ########################
#################################################

def util_demo():
    util_ghost_test(0, 0.5)  # display blue at one RGB at a time, fade=0, delay=0.5s
    util_color_palette(3, 5)  # display color palette, fade=3, delay=5s
    global_RGB_module_off(3)  # fade=3
    time.sleep(3)

def amazin_boot(cycles):
    # mimic smart-speaker boot; cycles=11 on actual smart speaker
    global_RGB_module_off(FadeRate.RATE_4000MS)
    lag = 1.32/2/rgbModulesNum_all  # delay calc for 1.32s per cycle
    # fade up to a dim blue
    set_color0(0, 255, 255)  # color0 = cyan
    set_color1(0, 0, 95)  # color1 = dim blue
    set_all_modules_to_color1()
    global_RGB_module_on_normal(7)
    time.sleep(3)
    # chase cyan over dim blue
    chase_1down(cycles, 2, lag)  # fade=3, lag
    global_RGB_module_off(FadeRate.RATE_4000MS)
    # chase amber over black
    set_color0(255, 191, 0)  # color0 = amber
    set_color1(0, 0, 0)  # color1 = black (off)
    chase_1down(cycles, 2, lag)  # fade=2, lag
    global_RGB_module_off(3)
    time.sleep(1.25)  # delay of 1.25s

def breathing_demo():
    global_RGB_module_off(FadeRate.RATE_4000MS)
    set_color0(0, 0, 0)  # color0 = black (off)
    set_color1(255, 255, 255)  # color1 = white
    # breathe a palette of colors, one at a time
    palette_list = [0xCC, 0xAA, 0x99, 0xBB, 0xEE, 0xDD, 0xFF]  # rgbcymw
    for color in palette_list:
        set_all_modules_color_configs(color, color, color, color, color, color, 0)
        breathe(1, 7, 2, 4, 2)  # cycles=1, fadeOn=7, timeOn=2s, fadeOff=4, timeOff=2s
    # breathe a double-rainbow (full rainbow viewable in every 180 degrees)
    set_all_modules_color_configs(0xB9, 0xDC, 0xEA, 0xB9, 0xDC, 0xEA, 0)  # select CBMRYGCBMRYG using gray code
    breathe(3, 7, 2, 4, 2)  # cycles=3, fadeOn=7, timeOn=2s, fadeOff=4, timeOff=2s
    # tequila sunset two-color breathing
    global_RGB_module_off(FadeRate.RATE_4000MS)
    set_color0(255, 191, 0)  # color0 = amber
    set_color1(47, 0, 0)  # color1 = dark red
    breathe_2colors(3, 7, 2, 4, 2)  # cycles=3, fadeOn=7, timeOn=2s, fadeOff=4, timeOff=2s
    global_RGB_module_off(3)
    time.sleep(1)

def breathing_flowers(cycles):
    set_all_modules_to_off()
    for i in range(round(cycles/2)):
        set_random_palette()
        set_all_modules_color_configs(0x80, 0xF0, 0x80, 0xF0, 0x80, 0xF0, 0)  # flower petals are odd RGBs
        breathe(1, 7, 2, 4, 1)  # cycles=1, fadeOn=7, timeOn=2s, fadeOff=4, timeOff=1s
        set_random_palette()
        set_all_modules_color_configs(0x0F, 0x08, 0x0F, 0x08, 0x0F, 0x08, 0)  # flower petals are even RGBs
        breathe(1, 7, 2, 4, 1)  # cycles=1, fadeOn=7, timeOn=2s, fadeOff=4, timeOff=1s

def flash_white(cycles, timeOn, timeOff):
    global_RGB_module_off(FadeRate.RATE_4000MS)
    set_color0(255, 255, 255)  # color0 = bright white
    set_all_modules_to_color0()
    breathe(cycles, 0, timeOn, 0, timeOff)  # cycles, fadeOn=0, timeOn, fadeOff=0, timeOff

def chasing_demo():
    set_all_modules_to_off()
    delay = 1/2/rgbModulesNum_all  # delay calculation for 1s per cycle
    set_color0(255, 255, 255)  # color0 = white
    set_color1(0, 0, 0)  # color1 = black (off)
    for fade in range(7, 0, -1):
        chase_1up(1, fade, delay)  # cycles=1, fade, delay
    set_all_modules_to_off()
    set_color1(95, 0, 0)  # color1 = dim red
    chase_1up(3, 2, delay)  # cycles=3, fade=2, delay
    chase_1down(3, 2, delay)  # cycles=3, fade=2, delay
    chase_1to2down(2, delay)  # smooth transition from chase_1down to chase_2down
    chase_2down(3, 1, delay)  # cycles=3, fade=1, delay
    set_color0(255, 0, 0)  # color0 = red
    set_color1(0, 0, 95)  # color1 = dim blue
    chase_2down(3, 0, delay)  # cycles=3, fade=0, delay
    set_all_modules_to_off()
    set_color1(0, 0, 255)  # color1 = blue
    chase_2colors_down(4, 2, delay)  # cycles=8, fade=2, delay
    set_all_modules_to_off()
    set_color0(255, 255, 0)  # color0 = yellow
    chase_2colors_down(4, 2, delay)  # cycles=8, fade=2, delay
    set_all_modules_to_off()
    set_color1(0, 0, 95)  # color1 = dim blue
    delay_list = [delay, 0.83*delay, 0.68*delay, 0.56*delay, 0.47*delay, 0.39*delay, 0.33*delay,
                  0.27*delay, 0.22*delay, 0.18*delay, 0.15*delay, 0.12*delay, 0.1*delay]
    for delay in delay_list:
        chase_2down(1, 1, delay)  # cycles=1, fade=1, delay ramping down
    delay_list.reverse()
    for delay in delay_list:
        chase_2up(1, 1, delay)  # cycles=1, fade=1, delay ramping up
    chase_2to1up(2, delay)  # smooth transition from chase_2up to chase_1up
    chase_1up(2, 2, delay)  # cycles=2, fade=2, delay
    for fade in range(2, 8):
        chase_1up(1, fade, delay)  # cycles=1, fade, delay
    global_RGB_module_off(3)
    set_all_modules_to_off()
    set_color0(0, 255, 15)  # color0 = green
    set_color1(0, 0, 0)  # color1 = black (off)
    for fade in range(7, 1, -1):
        chase_2in(1, fade, 1.5*delay)  # cycles=1, fade, 1.5*delay
    chase_2in(5, 2, 1.5*delay)  # cycles=5, fade=2, 1.5*delay
    for i in range(5):
        chase_2in(1, 2, 1.5*delay)
        chase_2out(1, 2, 1.5*delay)
    set_all_modules_to_off()
    set_color1(95, 71, 0)  # color1 = dim amber
    for i in range(3):
        chase_2in(1, 2, 1.5*delay)
        chase_2out(1, 2, 1.5*delay)
    set_color0(255, 255, 255)  # color0 = white
    for i in range(3):
        chase_2in(1, 2, 1.5*delay)
        chase_2out(1, 2, 1.5*delay)
    chase_2out(3, 2, 1.5*delay)  # cycles=3, fade=2, 1.5*delay
    # global_RGB_module_off(2)
    set_color0(255, 191, 0)  # color0 = amber
    set_color1(0, 95, 0)  # color1 = dim green
    for fade in range(2, 8):
        chase_2out(1, fade, 1.5*delay)  # cycles=1, fade, 1.5*delay
    global_RGB_module_off(3)
    time.sleep(1.5)

def flowing_demo():
    global_RGB_module_off(FadeRate.RATE_4000MS)
    set_all_modules_to_off()
    delay = 1/2/rgbModulesNum_all  # delay calc for 1s per cycle
    set_color0(95, 0, 0)  # color0 = dim red
    set_color1(0, 0, 0)  # color1 = black (off)
    for i in range(2):
        flow_up(4, delay, 0)  # fade=4, delay, color=0
        time.sleep(0.25)
        set_all_modules_to_off()
        global_RGB_module_on_normal(0)
        time.sleep(0.25)
    for i in range(2):
        flow_down(4, delay, 0)  # fade=4, delay, color=0
        time.sleep(0.16)
        flow_up(1, delay, 1)  # fade=1, delay, color=1
        time.sleep(0.16)
    for i in range(2):
        flow_up(4, delay, 0)  # fade=4, delay, color=0
        flow_up(1, delay, 1)  # fade=1, delay, color=1
    flow_up(4, delay, 0)  # fade=4, delay, color=0
    set_color1(255, 255, 255)  # color1 = white
    for i in range(2):
        flow_up(3, delay, 1)  # fade=3, delay, color=1
        flow_up(1, delay, 0)  # fade=1, delay, color=0
    flow_down(4, delay, 1)
    for i in range(3):
        time.sleep(0.16)
        flow_up(1, delay, 0)  # fade=1, delay, color=0
        flow_up(3, delay, 1)  # fade=3, delay, color=1
        time.sleep(0.16)
        flow_down(1, delay, 0)  # fade=1, delay, color=0
        flow_down(3, delay, 1)  # fade=3, delay, color=1
        set_color0(0, 95, 0)  # color0 = dim green
    set_all_modules_to_off()
    set_color0(255, 255, 0)  # color0 = yellow
    set_color1(0, 0, 159)  # color1 = medium blue
    for i in range(3):
        flow_2in(3, 1.5*delay, 0)  # fade=3, 1.5*delay, color=0
        time.sleep(1.5*delay)
        flow_2out(3, 1.5*delay, 1)  # fade=3, 1.5*delay, color=1
        time.sleep(1.5*delay)
        flow_2out(3, 1.5*delay, 0)  # fade=3, 1.5*delay, color=0
        time.sleep(1.5*delay)
        flow_2in(3, 1.5*delay, 1)  # fade=3, 1.5*delay, color=1
        time.sleep(1.5*delay)
    time.sleep(0.25)
    global_RGB_module_off(3)
    time.sleep(1.5)

def stacking_demo():
    global_RGB_module_off(FadeRate.RATE_4000MS)
    delay = 1.2/2/rgbModulesNum_all  # delay calc for 1.2s per cycle
    set_all_modules_to_off()
    set_color0(15, 127, 255)  # color0 = azure
    set_color1(0, 0, 0)  # color1 = black (off)
    stack_up(1, delay, 0)  # fade=1, delay, color=0
    time.sleep(1)
    set_color1(255, 223, 0)  # color1 = gold
    stack_down(1, delay, 1)  # fade=1, delay, color=1
    time.sleep(1)
    set_color0(127, 0, 255)  # color0 = violet
    stack_up(0, delay, 0)  # fade=0, delay, color=0
    time.sleep(1)
    set_color1(255, 127, 0)  # color1 = orange
    stack_down(0, delay, 1)  # fade=0, delay, color=1
    time.sleep(1)
    set_color0(0, 0, 0)  # color0 = black (off)
    stack_up(0, delay, 0)  # fade=0, delay, color=0
    global_RGB_module_off(1)
    time.sleep(1)

def rainbow_demo():
    # Rainbow Demo shows various ways to make 12-colors show at once.
    # In these examples, the twelve colors form a 12-color rainbow.
    twelve_color_rainbow(4, 1, 7)  # cycles=4, delay=1s, fade=7
    chasing_rainbow()
    twelve_color_rainbow(4, 1, 7)  # cycles=4, delay=1s, fade=7
    rainbow_swirl(8, 0.167, 3)  # cycles=8, delay=167ms, fade=3

def purple_raindrops_demo(cycles):
    # Psychedelic Lightning Demo
    global_RGB_module_off(FadeRate.RATE_4000MS)
    delay = 0.05
    fade = 2
    set_all_modules_to_off()
    set_color0(191, 0, 255)  # color0 = purple
    global_RGB_module_on_normal(fade)
    for i in range(cycles):
        reg = random.randint(0, rgbModulesNum_all - 1)  # random selection register index
        regp = reg + 1
        regm = reg - 1
        if regp == rgbModulesNum_all:
            regp = 0
        if regm == -1:
            regm = rgbModulesNum_all - 1
        set_two_modules_config(reg, 0x80, delay*2)  # select color 0 for reg 1st RGB
        set_two_modules_config(reg, 0x08, 0)  # select color 0 for reg 2nd RGB
        set_two_modules_config(regm, 0x08, delay/4)  # select color 0 for regm 2nd RGB
        set_two_modules_config(reg, 0x00, 0)  # select off for reg 2nd RGBs
        set_two_modules_config(regm, 0x00, delay)  # select off for regm 2nd RGB
        set_two_modules_config(regp, 0x80, 0)  # select color 0 for regp 1st RGB
        set_two_modules_config(regm, 0x80, delay/16)  # select color 0 for regm 1st RGB
        set_two_modules_config(regp, 0x00, 0)  # select off for regp 1st RGB
        set_two_modules_config(regm, 0x00, 0)  # select off for regm 1st RGB
        time.sleep(random.random())  # random delay
        reg = random.randint(0, rgbModulesNum_all - 1)  # random selection register index
        regp = reg + 1
        regm = reg - 1
        if regp == rgbModulesNum_all:
            regp = 0
        if regm == -1:
            regm = rgbModulesNum_all - 1
        set_two_modules_config(reg, 0x08, delay*2)  # select color 0 for reg 2nd RGB
        set_two_modules_config(reg, 0x80, 0)  # select color 0 for reg 1st RGB
        set_two_modules_config(regp, 0x80, delay/4)  # select color 0 for regp 1st RGB
        set_two_modules_config(reg, 0x00, 0)  # select off for reg 1st RGB
        set_two_modules_config(regp, 0x00, delay)  # select off for regp 1st RGB
        set_two_modules_config(regm, 0x08, 0)  # select color 0 for regm 2nd RGB
        set_two_modules_config(regp, 0x08, delay/16)  # select color 0 for regp 2nd RGB
        set_two_modules_config(regm, 0x00, 0)  # select off for regm 2nd RGB
        set_two_modules_config(regp, 0x00, 0)  # select off for regp 2nd RGB
        time.sleep(random.random())  # random delay

def random_demo():
    global_RGB_module_off(FadeRate.RATE_4000MS)
    set_all_modules_to_off()
    randomizer(75, 3, 0.2, 1)  # cycles=75, fade=3, delay=0.2s, mode=1
    randomizer(100, 3, 0.2, 2)  # cycles=100, fade=3, delay=0.2s, mode=2
    randomizer(100, 3, 0.2, 3)  # cycles=100, fade=3, delay=0.2s, mode=3
    global_RGB_module_off(3)
    time.sleep(1)

def breathing_log_demo():
    breathe_logscale(1, 2, 255, 255, 0)  # cycles=1, fade=2, color0 = yellow
    breathe_logscale(1, 3, 127, 0, 255)  # cycles=1, fade=3, color0 = violet
    breathe_logscale(1, 4, 255, 127, 0)  # cycles=1, fade=4, color0 = orange
    breathe_logscale(1, 5, 0, 127, 255)  # cycles=1, fade=5, color0 = azure
    breathe_logscale(1, 6, 255, 0, 127)  # cycles=1, fade=6, color0 = red-fushia
    breathe_logscale(1, 7, 127, 255, 0)  # cycles=1, fade=7, color0 = chartreuse

#################################################
# Execute the Bellow Patterns ###################
#################################################
chip_setup_and_status_check()
util_demo()
while True:
    amazin_boot(5)  # mimic smart-speaker boot, cycles=5 (11 on actual speaker)
    breathing_demo()
    breathing_flowers(10)
    flash_white(2, 0.2, 0.2)  # cycles=2, timeOn=200ms, timeOff=200ms
    chasing_demo()
    flowing_demo()
    stacking_demo()
    rainbow_demo()
    purple_raindrops_demo(25)
    random_demo()
    breathing_log_demo()

#Header
#Matthew Baker, Lewis Kidd, James Harleman, Nick Snodgrass
#Evergreens
#Dr. Melissa Collins and Dr. Brian Fiegel
#Engineering 1050
#October 27, 2026
#RVR Code First Draft
#Problem: Create a program to look for peppers and determine their ripeness
#Solution: Have the robot look for a triangle with color red or green and if it doesn't see it, move to the next location.
#          If it does, determine ripeness and move to next location if applicable
#References: Shape detect is from https://stackoverflow.com/questions/11424002/how-to-detect-simple-geometric-shapes-using-opencv,
#            color detect is from modules and in class work

#Imports
from picamera import PiCamera
from picamera.array import PiRGBArray
import numpy as np
import cv2
import time
import math
import sys
#import sphero_sdk
sys.path.append('/home/pi/sphero-sdk-raspberrypi-python')



from sphero_sdk import SpheroRvrObserver
rvr = SpheroRvrObserver()

rvr.wake()

def shape():
    #Purpose: Determine shape of pepper
    #Inputs: Pepper Number, color
    #Outputs: If the green or red image from above is a triangle
    #Notes: From https://stackoverflow.com/questions/11424002/how-to-detect-simple-geometric-shapes-using-opencv
    #Usage: used to determine shape of image
    camera = PiCamera()
    raw_capture = PiRGBArray(camera)
    time.sleep(0.1)
    camera.capture(raw_capture, format="bgr")
    img = raw_capture.array
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    ret,thresh = cv2.threshold(gray,127,255,1)

    contours,h = cv2.findContours(thresh,1,2)

    for cnt in contours:
        approx = cv2.approxPolyDP(cnt,0.1*cv2.arcLength(cnt,True),True)
        print (len(approx))
        if len(approx)==3: #Since most peppers are triangular in shape, this simplifies the shape into contours
                           #and determines if it is a pepper shape from that

            cv2.drawContours(img,[cnt],0,(0,255,0),-1)
            return True
        else:
            return False
            continue

def color(number):
    #Purpose: Determine color of pepper
    #Inputs: image
    #Outputs: If the image is green, red, or not
    #Notes: None
    #Usage: used to determine color of image
    camera = PiCamera()
    raw_capture = PiRGBArray(camera)
    time.sleep(0.1)
    camera.capture(raw_capture, format="bgr")
    image = raw_capture.array
    blue, green, red = image.mean(axis=(0,1))
    print(f"Red: {red:.1f}")
    print(f"Green: {green:.1f}")
    print(f"Blue: {blue:.1f}")
    camera.close()

    if shape == True: #since we only want things that are triangle and red/green,
                      #we call the shape function here so it doesn't create two seperate false positives
        if red > blue and red > green:
            number -= 1    #This reduces the pepper number count called in look_at_pepper
            return "Ripe pepper found" #normal peppers tend to grow more red as they ripen, theres obviously exceptions,
                                       #but that would be for a future build of this

        elif green > red and green > blue:
            number -= 1    #This reduces the pepper number count called in look_at_pepper
            return "Unripe pepper found" #normal peppers tend to be more green when they are unripe, theres obviously exceptions,
                                        #but that would be for a future build of this

        else:
            return "No pepper found"
    else:
        return "No pepper found"

    return 0

def look_at_pepper(s):
    #Purpose: Drive to pepper and look at it, this is our main function
    #Inputs: Pepper Number, shape
    #Outputs: If the pepper is ripe, unripe, or not a pepper
    #Notes: None
    #Usage: used to take number of peppers and drive to all of them
    pepper_number = int(input("How many peppers? "))


    while pepper_number > 0: #While loop to move between peppers
        #Checking pepper color
        #Calls the getDominantColor function from camera_robot_thing.py whenever the inputted pepper number is larger than 1
        color(pepper_number) #This calls the color function, which internally calls the shape function




        #driving between peppers
        rvr.drive_with_heading(speed=s,heading=0,flags=1,)
        time.sleep(2)
        rvr.drive_with_heading(speed=s,heading=270,flags=0,)
        time.sleep(2)
        rvr.drive_with_heading(speed=s,heading=0,flags=0,)
        time.sleep(30)
    return "No More Peppers"

        #With the above block, the robot will back up, turn right, drive straight, then turn left,
        #before driving straight to look at the pepper, no matter how it's oriented

    print("No more peppers") #Print when it runs out of peppers

#This is how we *call* the function and ultimately allow for an interruption and closing of the rvr object

if __name__ == '__main__':
    try:  #thing to try doing that may generate an exemption
        look_at_pepper(60)
    except KeyboardInterrupt:
        print("User ended by pressing Ctrl+C")
    finally:
        #what to do before we exit the block
        rvr.close()
i want to be able to connect to the esp first via wifi hotspot - step 1. 1.a i need to tell user "calibrated already", reset if you want to calibrate again by chcking the calibration done flag.  then i will need to calibrate it first

calibration means: step 2: i want to set start point when the lamp is closed by reading the feedback pin.
then i want to goto next step. which is rotate forward with speed 25. i want to then stop the motor rotation at the highest open point. i want to read the signal on the feedback pin and mark that as the end point. the start stop for calibration step should be triggered by buttons on the html page that is hosted by the esp. 

once start and stop points are registered i want to set a flag calibration done. can this be stored in ram to persist boots? setting flag is step 3

step 4 will be question to connect to wifi ssid, password or continue operation in wifi mode to control it via direct connection to it via wifi just like in the config step.

i want the reset pin if held for longer than 5 seconds to goto step 1. 


i want to create 3 animations. open fully -> starts from close to full open. close fully -> close from whichever state. open to level say 40%. and these three animations need to be reachable via http. 



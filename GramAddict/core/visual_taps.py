import random
import logging
from time import sleep

logger = logging.getLogger(__name__)

def tap_send_button(device, jitter: int = 12):

#    print("Device type:", type(device))
 #   print("Device attributes:", dir(device))
  #  print("DeviceV2 type:", type(device.deviceV2))
   # print("DeviceV2 attributes:", dir(device.deviceV2))


    """
    Tap on the Instagram DM send button based on screen size.
    Adds small random jitter to simulate human behavior.

    Args:
        device: uiautomator2 / DeviceFacade object
        jitter: max +/- pixel offset in both directions
    """
    info = device.get_info()

# from device_facade.py: 
#device.get_info()['displayWidth']}x{device.get_info()['displayHeight']}

    screen_width = info['displayWidth']
    screen_height = info['displayHeight']


    # From screenshot: bottom-right corner
    base_x = int(screen_width * 0.95)   # ~95% width
    base_y = int(screen_height * 0.94)  # ~94% height

    rand_x = base_x + random.randint(-jitter, jitter)
    rand_y = base_y + random.randint(-jitter, jitter)

    logger.info(f"Tapping SEND at ({rand_x}, {rand_y})")

    device.deviceV2.click(rand_x, rand_y)


    # Small random sleep to mimic human tap
    sleep(random.uniform(0.5, 1.5))

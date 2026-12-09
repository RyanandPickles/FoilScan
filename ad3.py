import time 
import ctypes  #lets python use the C library and interact with ad3
import numpy as np  # used to speed up the calculations

# waveforms library, talks w ad3
dwf = ctypes.cdll.LoadLibrary("/Library/Frameworks/dwf.framework/dwf")

# returns deviceID
def connect():
    #empty number, holds the AD3 ID
    deviceID = ctypes.c_int()
    #-1 for first one, .byref --> fills deviceID
    dwf.FDwfDeviceOpen(ctypes.c_int(-1), ctypes.byref(deviceID))
    # checks if successful
    if deviceID.value == 0:
        # msg gets created with max 2k char
        msg = ctypes.create_string_buffer(2000)
        #gets error message
        dwf.FDwfGetLastErrorMsg(msg)
        # prints error msg on terminal, .value gets message and .decode formats in string
        raise RuntimeError("error:" + msg.value.decode())
    else:
        #this line is rlly important bc it turns auto configure off, bc if u turn it on what happens
        # is that the device will turn on itself and it might send a new freq but with old amplitude, etc.
        # which would cause a mismatch
        dwf.FDwfDeviceAutoConfigureSet(deviceID, ctypes.c_int(0))
        #turns on the osillscope inputs
        dwf.FDwfAnalogInChannelEnableSet(deviceID, ctypes.c_int(-1), ctypes.c_int(1))
        # sets both channel voltage measuring range to -2.5, 2.5 v
        dwf.FDwfAnalogInChannelRangeSet(deviceID, ctypes.c_int(-1), ctypes.c_double(5))
        #sends two settings to ad3, #rec off
        dwf.FDwfAnalogInConfigure(deviceID, ctypes.c_int(1), ctypes.c_int(0))
        time.sleep(2)
        return deviceID


def disconnect(deviceID):
    for channel in range(2):
        #stops by doing .c_int(0)
        dwf.FDwfAnalogOutConfigure(deviceID, ctypes.c_int(channel), ctypes.c_int(0))
    dwf.FDwfDeviceClose(deviceID)
# gen wave
def wave(deviceID, channel, freq, amplitude):
    channel = ctypes.c_int(channel)
    #node, "address" for the wave
    node = ctypes.c_int(0)
    #turns node on 
    dwf.FDwfAnalogOutNodeEnableSet(deviceID, channel, node, ctypes.c_int(1))
    #sine wave
    dwf.FDwfAnalogOutNodeFunctionSet(deviceID,channel, node, ctypes.c_ubyte(1)) 
    dwf.FDwfAnalogOutNodeFrequencySet(deviceID, channel,node, ctypes.c_double(freq))
    dwf.FDwfAnalogOutNodeAmplitudeSet(deviceID, channel, node, ctypes.c_double(amplitude))
    #offset
    dwf.FDwfAnalogOutNodeOffsetSet(deviceID,channel, node, ctypes.c_double(0))
    dwf.FDwfAnalogOutConfigure(deviceID, channel,ctypes.c_int(1))

def record_wave(deviceID, channel, rate,buffer, settle):
    dwf.FDwfAnalogInFrequencySet(deviceID, ctypes.c_int(channel),ctypes.c_double(rate))
    dwf.FDwfAnalogInBufferSizeSet(deviceID, ctypes.c_int(channel), ctypes.c_int(buffer))
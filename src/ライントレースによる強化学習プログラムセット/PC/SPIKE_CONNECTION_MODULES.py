import time

def get_ref_data(serial):
    message = receive_message(serial)
    cnv_msg = convert_message(message)
    ref_list = convert_ref_data(cnv_msg)
    return ref_list
def get_gyro_data(serial):
    messgae = receive_message(serial)
    cnv_msg = convert_message(messgae)
    yaw_data = convert_yaw_data(cnv_msg)
    gyro_data = yaw2gyro(yaw_data)
    return gyro_data

def send_message(serial,message):
    time.sleep(1.0)
    cmd = str(message) + "+"
    serial.write(cmd.encode())
    print("send data : {}".format(message))

def receive_message(serial):
    print("wait Data from SPIKE  ....")
    message = ""
    message1 = ""
    while True:
        msg = serial.read_all()
        msg = msg.decode('utf-8')
        message = message + msg
        if message.find("@") != -1:
            message = message.split("+++")
            message1 = message[1]
            break
    return message1

def convert_message(message):
    cnv_msg = list(message.replace("]","").replace("[","").split(","))
    return cnv_msg

def convert_ref_data(ref_list):
    cnv_ref_list = []
    for i,text in enumerate(ref_list):
        val = int(text)
        cnv_ref_list.append(val)
    return cnv_ref_list

def convert_yaw_data(yaw_list):
    cnv_yaw_list = []
    for i,text in enumerate(yaw_list):
        val = int(text)
        if val < 0 :
            diff = 180 + val
            result = 180 + diff
        else:
            result = int(text)
        cnv_yaw_list.append(result)
    return cnv_yaw_list

def yaw2gyro(yaw_list):
    gyro_list = []
    first_val = yaw_list[0]
    for yaw in yaw_list:
        if yaw < first_val:
            diff = first_val - yaw
            result = 360 -diff
        else:
            result = yaw - first_val
        gyro_list.append(result)
    return gyro_list

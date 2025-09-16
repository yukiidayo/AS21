# 必要ライブラリをインポート
import os
import serial
import numpy as np
import matplotlib.pyplot as plt
import SPIKE_CONNECTION_MODULES as spike

# SPIKEとシリアル通信を行う関数
def connect_spike(COM_PORT_NUMBER : str):
    print("Connecting to SPIKE ....")
    ser = serial.Serial(COM_PORT_NUMBER, 115200, timeout=10)
    print("Connected to SPIKE")
    return ser

# 反射光データリストをnumpy配列に変換する関数
def prepare_fb_element_ref(ref_list):
    ref = np.array(ref_list)
    np.set_printoptions(suppress=True) 
    return ref

# ジャイロデータリストから走行経路描画のためのデータに加工する関数
def prepare_fb_element_gyro(gyro_list, plot_interval):
    gyro = np.zeros(0)
    X = np.zeros(0)
    Y = np.zeros(0)
    element_cnt = 1
    for i in range(len(gyro_list)):
        gyro_data_float = float(abs(gyro_list[i]))
        gyro = np.append(gyro,gyro_data_float)
        np.set_printoptions(suppress=True) 
        cosgy = plot_interval * np.cos(np.radians(gyro)) * -1 * (1/len(gyro_list))
        singy = plot_interval * np.sin(np.radians(gyro))
        X = np.append(X, np.sum(cosgy[0:element_cnt]))
        Y = np.append(Y, np.sum(singy[0:element_cnt]))
        element_cnt += 1 
    return X, Y

# フィードバック値を算出する関数
def feedback(ref,bound):
    _ref_abs = np.abs(ref) 
    error1 = np.count_nonzero(_ref_abs < bound - 3)
    error2 = np.count_nonzero(bound + 3 < _ref_abs)
    point = len(_ref_abs) - (error1 + error2)
    #print(_ref_abs)
    print("error1: {0}, error2: {1}, point: {2}".format(error1,error2,point))
    _fb_val = (100 / point) - 2
    print("fb_now : {0}".format(_fb_val))        
    _fb_val_str = str(_fb_val)
    return _fb_val_str

# ライトレースの経路を描画する関数
def plot_trace_run_route(axis, X_data, Y_data, Lap_list, color_list):
    for i in range(len(X_data)):
        Lap_list.append(i+1)
        axis = axis.twinx()   
        if i > len(color_list)-1:
            color = i % len(color_list)
        else :
            color = i
        axis.plot(X_data[i], Y_data[i] , color=color_list[color],alpha=0.8, linewidth = 2.0, label=str(Lap_list[i])+" -Lap" )
        axis.axes.xaxis.set_visible(False)
        axis.axes.yaxis.set_visible(False)
        axis.legend(bbox_to_anchor=(1, 1), loc='upper right', borderaxespad=0, fontsize=10)

# ライントレースの一部分を描画する関数
def plot_line_forcus(axis, X_data, Y_data, Lap_list, color_list):
    color = 0
    axis.plot()
    for i in range(len(X_data)):
        Lap_list.append(i+1)
        axis = axis.twinx()
        temp_x = X_data[i]
        temp_x = temp_x[0:round(len(temp_x)/5)]
        temp_y = Y_data[i]
        temp_y = temp_y[0:round(len(temp_y)/5)]
        axis.set_xlim([np.min(temp_x)-0.5, np.max(temp_x)+0.5])
        axis.set_ylim([np.min(temp_y)-100, np.max(temp_y)+100])
        if i > len(color_list)-1:
            color = i % len(color_list)
        else :
            color = i
        axis.plot(temp_x, temp_y , color=color_list[color],alpha=0.8, linewidth = 2.0, label=str(Lap_list[i])+" -Lap" )
        """axis.axes.xaxis.set_visible(False)
        axis.axes.yaxis.set_visible(False)"""
        axis.legend(bbox_to_anchor=(1, 1), loc='upper right', borderaxespad=0, fontsize=10)

# フィードバックの履歴の情報を指定する関数
def make_label(axis, Lap_list, plot_list, mark, label, color):
    axis.plot(Lap_list, plot_list, marker=mark, label=label)
    for i in range(len(Lap_list)):
        axis.annotate(str(round(plot_list[i],2)), xy=(Lap_list[i]-1, plot_list[i]+1), size=5, color=color)

# フィードバックの履歴を描画する関数
def plot_feedback_history(axis, Lap_list, feed_history, steer_list):
    make_label(axis, Lap_list, feed_history, "o","feedback_val_now" , "blue")
    make_label(axis, Lap_list, steer_list, "^","steer_now" , "red")
    next_steer_list = np.array(steer_list)-np.array(feed_history)
    make_label(axis, Lap_list, next_steer_list, "^", "next_steer", "green")
    axis.legend(fontsize=10)

# 描画をまとめて行う関数
def plot_course2(X_big_list, Y_big_list, gyro_list, plot_interval, Lap_plot, feed_history, steer_list):
    X, Y = prepare_fb_element_gyro(gyro_list, plot_interval)
    Lap_list = []
    color_list = ["blue", "green", "red", "cyan", "magenta", "yellow", "black"]
    X_big_list.append(X)
    Y_big_list.append(Y)
    fig = plt.figure(figsize=(6,6))

    # 走行経路描画設定
    ax1 = plt.subplot2grid((2,3), (0,0),title = "trace run route",colspan=2)
    ax1.axes.xaxis.set_visible(False)
    ax1.axes.yaxis.set_visible(False)
    ax1.set_xlabel('x')
    ax1.set_ylabel('y')
    plot_trace_run_route(ax1, X_big_list, Y_big_list, Lap_list, color_list)

    # フィードバック値描画設定
    ax2 = plt.subplot2grid((2,3), (0,2), title = "feedback history", xlim = (-1,11), ylim = (-20,100), rowspan=2)
    plot_feedback_history(ax2, Lap_list, feed_history, steer_list)

    # スタートライントレース部分描画設定
    ax3 = plt.subplot2grid((2,3), (1,0), title = "line focus", colspan=2)
    ax3.axes.xaxis.set_visible(False)
    ax3.axes.yaxis.set_visible(False)
    plot_line_forcus(ax3, X_big_list, Y_big_list, Lap_list, color_list)

    dirname = "output/"
    if len(X_big_list) == 1:
        os.makedirs(dirname, exist_ok=True)

    plt.savefig(dirname + str(Lap_plot) + '-plot.png')
    plt.show()
    plt.close()
    Lap_plot += 1
    return X_big_list, Y_big_list, Lap_plot

""" 
SPIKE_CONNECTION_MODULES から用いている関数説明
---------------------------------------------------------------------------
 -> spike.send_message(ser, message) : spikeへmessageを送信する関数 
 -> spike.get_ref_data(ser)          : spikeから反射光データを受信する関数
 -> spike.get_gyro_data(ser)         : spikeからジャイロデータを受信する関数
---------------------------------------------------------------------------
"""
def main():
    print("start Program")
    ser = connect_spike("COM6")
    f_val = ""
    f_val_list = []
    error_flag = False
    Lap_plot = 1
    X_big_list = []
    Y_big_list = []
    feed_history = []
    try:
        while True:
            plot_interval = 100

            # フィードバック値とフィードバックフラグによって送るメッセージを分岐させる処理
            if f_val == "":
                spike.send_message(ser,"0")
            elif error_flag == True:
                spike.send_message(ser,error_f_val)
                error_flag = False
            else :
                print(f_val)
                spike.send_message(ser,f_val)
            
            # 反射光データとジャイロデータを取得する処理
            ref_list = spike.get_ref_data(ser)
            spike.send_message(ser, "ok")
            gyro_list = spike.get_gyro_data(ser)
            spike.send_message(ser, "ok")
            steer_list = spike.get_ref_data(ser)
            
            # 反射光データからフィードバック値を算出する処理
            fb_data = prepare_fb_element_ref(ref_list)
            f_val = feedback(fb_data, 63)

            
            # フィードバック値が前回より大きい場合、前回のフィードバック値からエラーフィードバック値を算出する処理
            if len(f_val_list) != 0 and f_val_list[-1] <= float(f_val):
                print("feedback error")
                error_f_val = f_val_list[-1] * (-0.5)
                feed_history.append(error_f_val)
                f_val_list.pop(-1)
                error_flag = True
            else:
                print("normal feedback")
                f_val_list.append(float(f_val))
                feed_history.append(float(f_val))
            
            # ジャイロデータから走行経路を描画する処理
            X_big_list, Y_big_list, Lap_plot = plot_course2(X_big_list, Y_big_list, gyro_list, plot_interval, Lap_plot, feed_history, steer_list)

    # Ctrl + Cを押した時の例外処理
    except KeyboardInterrupt:
        print('stop!')
        ser.close()

if __name__ == '__main__':
    main()
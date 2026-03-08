import json
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np
import sys
import math
#from tqdm import tqdm
import scipy.signal


class plot_json():
    def __init__(self, name,len_bw,len_interval,count):
        self.filename = name  # 'data.json'
        self.len_bw=len_bw
        self.len_interval=len_interval
        self.count=count
    def plot_throughput(self):
        fig, ax = plt.subplots(figsize=(15,8))
        ax.tick_params(labelsize=15)
        ax.set_ylabel("throughput(Mbits/s)", fontsize=18)
        ax.set_xlabel("time(s)", fontsize=18)
        with open(self.filename) as f_small:
            data = json.load(f_small)
        y_throughput = [(float(interval["streams"][0]["bits_per_second"]) ) / (math.pow(10, 6)) for interval in data["intervals"]]
        y_throughput=y_throughput[0:200]
        mean_throughput=sum(y_throughput)/len(y_throughput)
        y_smooth=scipy.signal.savgol_filter(y_throughput,3,2)
        time_step = len(y_throughput)
        time_data = [time*self.len_interval for time in range(1,time_step+1)]

        plt.tick_params(labelsize=15)
        gap=1
        start=0
        ax.axhline(mean_throughput, color='red', linestyle='--', linewidth=1, label='Mean Throughput: {:.2f} Mbits/s'.format(mean_throughput))
        # ax.plot(time_data[start::gap], y_smooth[start::gap],color='#FF8000', linestyle='-',linewidth=1,label='two paths')
        ax.plot(time_data[start::gap], y_throughput[start::gap], color='#FF8000', linestyle='-', linewidth=1,label='two paths')
        ax.legend(fontsize=20)
        # ax[1].legend(fontsize=20)
        # ax[0].grid(ls='-')
        # ax[1].grid(ls='-')
        fig.savefig(str(self.count)+'1.pdf')
        #self.count_name = self.count_name + 1
        #plt.show()
        # plt.close()
#cc1=["drl"]
cc1=["lia","olia","balia","wvegas","pcc"]
for i in range(len(cc1)):
    cc = cc1[i]
    a = plot_json(name= '0' + cc +'_clientmp_iperf_rtt.json', len_bw=10, len_interval=1,count=i)
    a.plot_throughput()

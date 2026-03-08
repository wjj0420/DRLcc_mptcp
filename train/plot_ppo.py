#read me timestep 8, 1.44s
import math
import random

import numpy as np
import matplotlib.pyplot as plt
import scipy.signal
data = np.load('reward.npy', allow_pickle = True)
print(len(data))
print(type(data))
# for i in range(100,len(data)):
    # if data[i]<30:
    #     data[i] = 30
data =data[:800:1]
# data=scipy.signal.savgol_filter(data,17,2)
time_step = len(data)
time_data = [time for time in range(1,time_step+1)]
fig, ax = plt.subplots(figsize=(15,8))
ax.plot(time_data, data,color='#FF8000', linestyle='-',linewidth=1,label='two paths')
fig.show()
fig.savefig('reward.pdf')
print(np.mean(data))
print(type(list(data)))
print(math.log(30000000))
random_int=[]
# for _ in range(40):
#     random_int.append(random.randrange(5,50))
#     # random_int.append(round(random.random(),2))
# print(random_int)

# [0.36, 0.54, 0.31, 0.94, 0.84, 0.74, 0.81, 0.49, 0.01, 0.29, 0.01, 0.03, 0.14, 0.1, 0.3, 0.66, 0.52, 0.89, 0.69, 0.4, 0.21, 0.33, 0.8, 0.65, 0.42, 0.89, 0.37, 0.32, 0.09, 0.94, 0.49, 0.76, 0.89, 0.51, 0.46, 0.69, 0.7, 0.28, 0.98, 0.2]
#[37, 80, 47, 49, 65, 58, 31, 65, 40, 21, 67, 68, 53, 74, 44, 89, 75, 69, 18, 22, 97, 63, 99, 34, 20, 6, 99, 45, 37, 46, 51, 39, 96, 27, 61, 38, 71, 94, 38, 64]
# [80, 30, 40, 30, 50, 50, 110, 20, 100, 100, 50, 90, 80, 70, 20, 60, 40, 100, 60, 40, 90, 60, 100, 30, 90, 40, 10, 40, 80, 70, 110, 90, 60, 90, 30, 30, 80, 100, 80, 10]
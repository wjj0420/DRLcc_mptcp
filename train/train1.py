import os
import gym
import numpy as np
import matplotlib.pyplot as plt
import tensorflow as tf
from envwrapper import TCP_Env_Wrapper
from stable_baselines.common.policies import MlpPolicy
from stable_baselines.common.policies import LstmPolicy
from stable_baselines.common.policies import FeedForwardPolicy
from stable_baselines.bench import Monitor
from stable_baselines.results_plotter import load_results, ts2xy
from stable_baselines import A2C
from stable_baselines import PPO1
import sysv_ipc
import time

arch = [256,256]
training_sess=None
h=16
action_all=[0]*h*4
class MyMlpPolicy(MlpPolicy):
    def __init__(self, sess, ob_space, ac_space, n_env, n_steps, n_batch, reuse=False, **_kwargs):
        super(MyMlpPolicy, self).__init__(sess, ob_space, ac_space, n_env, n_steps, n_batch, reuse, net_arch=[{"pi":arch, "vf":arch}],
                                         **_kwargs)

#设置环境
shrmem_r = sysv_ipc.SharedMemory(12345)
shrmem_w = sysv_ipc.SharedMemory(123456)
env=TCP_Env_Wrapper(name="drl",shrmem_r=shrmem_r,shrmem_w=shrmem_w)

#设置模型
gamma =0.99
print("gamma = %f" % gamma)
# model = A2C(MyLstmPolicy, env, verbose=1, param_noise=None, actimax_queue_size=[80,120]on_noise=None)
model = PPO1(MlpPolicy, env, verbose=1)
model.load('step/drl_1_890')
for i in range(891,1091):
    model.learn(total_timesteps=(1000))
    # model.save('asy5_50/drl_1_'+ str(i))
# PID = 6722
# os.system('sudo kill ' + str(PID))
# model = PPO1.load('100_10/drl104')
# model = PPO1.load('step/drl_1_580')
# obs = env.reset()
# max_size = 10000
# # di = {'obs':[None] * max_size,'act':[None] * max_size, 'rewards':[None] * max_size, 'next_obs':[None] * max_size,'done':[None] * max_size}
# i = 0
# while(i < max_size - 1):`````````````````
#     action = model.predict(obs)[0]
#     new_obs, rewards, done, info = env.step(action)
#     # di['obs'][i] = obs
#     # di['act'][i] = action
#     # di['rewards'][i] = rewards
#     # di['done'][i] = done
#     # di['next_obs'][i] = new_obs
#     obs = new_obs
#     i = i + 1;
#     print(i)
# np.save('n.npy', di)
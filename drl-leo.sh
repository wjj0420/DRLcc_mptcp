#!/bin/bash


cd DRL_CC


#make || exit

#sudo insmod drl.ko || exit


gcc main.c -o a.out

./a.out &

cd ../train

python3 ../train/train.py &

sudo python ../train/401subflow.py &


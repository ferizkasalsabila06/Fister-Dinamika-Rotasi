# Four spin-down graphs generated with Gnuplot from the simulation CSV files.
set datafile separator ","
set terminal pngcairo size 1800,1100 enhanced font "Arial,14"
set grid xtics ytics
set key top right

# Graph 1: RK4 angular velocity compared with the analytical solution.
set output "figures/graph_1_angular_velocity.png"
set title "Electric Fan Angular Velocity After Power Shutdown"
set xlabel "Time (s)"
set ylabel "Angular Velocity (rad/s)"
plot "data/baseline_data.csv" every ::1 using 1:2 with lines lw 2 title "RK4 numerical", \
     "data/baseline_data.csv" every ::1 using 1:3 with lines lw 2 dt 2 title "Analytical"
unset output

# Graph 2: angular acceleration against time.
set output "figures/graph_2_angular_acceleration.png"
set title "Electric Fan Angular Acceleration After Power Shutdown"
set xlabel "Time (s)"
set ylabel "Angular Acceleration (rad/s^{2})"
plot "data/baseline_data.csv" every ::1 using 1:4 with lines lw 2 title "RK4-derived", \
     "data/baseline_data.csv" every ::1 using 1:5 with lines lw 2 dt 2 title "Analytical"
unset output

# Graph 3: moment-of-inertia variation.
set output "figures/graph_3_effect_of_inertia.png"
set title "Effect of Moment of Inertia on Fan Deceleration"
set xlabel "Time (s)"
set ylabel "Angular Velocity (rad/s)"
plot "data/inertia_variation.csv" every ::1 using 1:2 with lines lw 2 title "I = 0.03 kg*m^{2}", \
     "data/inertia_variation.csv" every ::1 using 1:3 with lines lw 2 title "I = 0.05 kg*m^{2}", \
     "data/inertia_variation.csv" every ::1 using 1:4 with lines lw 2 title "I = 0.07 kg*m^{2}"
unset output

# Graph 4: damping-coefficient variation.
set output "figures/graph_4_effect_of_damping.png"
set title "Effect of Damping Coefficient on Fan Deceleration"
set xlabel "Time (s)"
set ylabel "Angular Velocity (rad/s)"
plot "data/damping_variation.csv" every ::1 using 1:2 with lines lw 2 title "B = 0.01 N*m*s", \
     "data/damping_variation.csv" every ::1 using 1:3 with lines lw 2 title "B = 0.02 N*m*s", \
     "data/damping_variation.csv" every ::1 using 1:4 with lines lw 2 title "B = 0.03 N*m*s"
unset output

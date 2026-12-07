---
title: R2-WAITER
slug: r2-waiter
type: project
order: 6
category: AUTONOMOUS RESTAURANT ROBOTICS
role: Robotics & Control Engineer
highlight: ROS 2 Foxy · 9.29% TSP savings · 20/20 tests
summary: Autonomous ROS 2 service robotics project featuring an exact TSP route planner saving 9.29% travel distance, Nav2 DWB navigation, a PyQt5 operator UI, and a 20-test suite.
status: completed
featured: true
technologies:
  - Python
  - PyQt5
  - ROS 2 Foxy
  - Nav2
  - TurtleBot3
  - Gazebo
links:
  repository: https://github.com/yousefattaff/R2-WAITER
media:
  image: /graduation/r2_waiter_portfolio_renders.png
  video: /projects/r2-waiter.mp4
what_it_does: Plans optimal multi-table delivery tours with an exact TSP/2-opt solver, monitors Nav2 goal progress with a stuck watchdog, and updates an interactive animated face.
architecture:
  - "Select up to three tables in PyQt5 while exact TSP/2-opt minimizes distance and keeps kitchen last."
  - "ROS 2 Foxy Nav2 DWB guides TurtleBot3 Waffle across a generated 400x300 Gazebo occupancy map."
  - "ProgressWatchdog cancels stalled goals while strict GoalStatus verification excludes failed tables."
key_features:
  - "Pure-Python route planner cuts multi-table delivery distance by 9.29% (10.456 m down to 9.485 m)."
  - "Zero-ROS mission simulator verifies both nominal multi-table runs and stuck-goal watchdog cancellation."
  - "20 of 20 Pytest tests pass; distinct physical graduation robot won 3rd place in Egypt in 2024."
---

# Graduation project

R2-Waiter is my autonomous service robot graduation project at MUST in 2024. It won 3rd place at the International Gathering of Artificial Intelligence in Egypt. The physical robot uses ROS2, LiDAR, an Intel RealSense D435i camera, and NVIDIA Jetson Nano running Ubuntu Linux.

# Repository implementation

The linked R2-WAITER repository contains a ROS 2 Foxy (`Nav2 0.4.x`) restaurant simulation with a hardened PyQt5 operator controller, DWB planner bringup, generated `400x300` occupancy map, pure-Python TSP/2-opt route planner saving 9.29% travel distance, `ProgressWatchdog` stalled-goal recovery, zero-ROS mission simulator, and 20 passing Pytest tests; the physical graduation robot's hardware is documented separately above.

# What was my personal contribution? (en)

In R2-WAITER, I built the operator interface that sent ROS navigation goals so the restaurant robot could move from table to table, as recorded in my public resume. I worked with a six-person graduation team. The physical robot integrated SLAM, sensor fusion, navigation, customer ordering, and an interactive face.

# How does the restaurant simulation work? (en)

In the public ROS 2 Foxy simulation, the PyQt5 operator picks up to three tables, and a pure-Python TSP and 2-opt route planner cuts tour length by 9.29% from 10.456 meters to 9.485 meters while keeping the kitchen terminal. Nav2 DWB drives TurtleBot3 Waffle across a generated 400x300 Gazebo map while ProgressWatchdog cancels stalled goals, strict status checks prevent false arrivals, and 20 Pytest tests plus a zero-ROS simulator verify behavior offline.

# إيه مساهمتي في روبوت التخرج؟ (ar)

سيرتي الذاتية بتوثّق إني بنيت واجهة المشغّل اللي بتبعت ROS navigation goals عشان روبوت المطعم يتحرك بين الترابيزات. اشتغلت ضمن فريق تخرج من ستة أشخاص. الروبوت الفعلي دمج SLAM و sensor fusion والملاحة وطلبات العملاء ووجه تفاعلي.

# محاكاة المطعم بتشتغل إزاي؟ (ar)

في محاكاة ROS 2 Foxy العامة، المشغّل بيختار لحد ثلاث ترابيزات عبر واجهة PyQt5، وخوارزمية TSP/2-opt بتقلل مسافة الرحلة بنسبة 9.29% من 10.456 متر لـ 9.485 متر مع إرجاع الروبوت للمطبخ في النهاية. Nav2 DWB بيحرّك TurtleBot3 في Gazebo على خريطة 400x300، و ProgressWatchdog بيلغي الأهداف المتوقفة، مع 20 اختبار Pytest ناجح.

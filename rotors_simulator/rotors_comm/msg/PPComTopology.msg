Header header

# IDs of the nodes
string[] node_id

# Role of the node
string[] node_role

# Dead of alive
bool[] node_alive

# Odometry of the node
nav_msgs/Odometry[] node_odom

# Distance measurent as 1xM array from the NxN disMatrix
float32[] range

# UWB working condition (0:LOS, 1:S-NLOS, 2:H-NLOS) as 1xM array from the NxN disMatrix
int32[] loscheck

# Received Signal Strength as 1xM array from the NxN disMatrix
float32[] rss
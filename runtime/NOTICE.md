# Runtime credits and asset sources

The competition bundle includes the organizers’ 20-joint robot model, URDF and SRDF, Webots controller bridge, gait parameters, kick and get-up data, and 3v3 referee. The two robot colours share their kinematics. Motion and model packages retain their original package notices and author credits.

| Component | Source or license |
| --- | --- |
| ROS message definitions | Hamburg Bit-Bots · [bitbots_msgs](../ros/src/bitbots_msgs/LICENSE) · [humanoid_league_msgs](../ros/src/humanoid_league_msgs/LICENSE) |
| Motion code and splines | [Hamburg Bit-Bots](../ros/src/soccerx_motion/LICENSE-MIT) · Rhoban and Quentin Rouxel credits in the source headers |
| Rotation conversions | [Autonomous Intelligent Systems Group, University of Bonn](../ros/src/soccerx_motion/LICENSE-rot-conv) |
| Robot description | [kinetik_urdf package metadata](../ros/src/kinetik_urdf/package.xml) |
| Webots binary | [Cyberbotics R2025a release](https://github.com/cyberbotics/webots/releases/tag/R2025a) |
| Ball, joint, grass and net | [Cyberbotics original files, checksums and locations](assets.json) · [Webots asset license](https://cyberbotics.com/webots_assets_license) |

The installer retrieves the simulator and its four resources separately. Use the Cyberbotics assets only with Webots. The runtime works on temporary copies of the ball and robots when applying the match parameters. Retain all third-party notices.

# BR-003 BioCat-01
Independent rigid-flexible biomimetic cat design candidate. BR-002 remains Octopus arm. Dimensions are engineering assumptions, not animal measurements. Eight sagittal leg DOF are modeled by FK/IK; head, spine and segmented tail preview geometry is static. The 24-frame diagonal foot path is a kinematic example, not a dynamically stable gait. Servo sizing, mechanical stops, collision checking, force analysis, tendons, pneumatic chamber geometry, soft pads, print-ready joint design and FEM remain HOLD.
Run from BioRobot-Studio with sibling Core venv:
python examples/BR-003/test_kinematics.py
python examples/BR-003/generate.py --output <new-directory>
Exports GLB skeleton, four separate cylindrical CAD link blanks with STEP/STL/GLB and geometry reports, and stand/crouch/foot-path JSON. No manufacturing release. P52 regression pending.

"""ROS motion requests for the six players."""
import math

NAMES = ("neck","head", *(f"{s}_arm_{i}" for s in "LR" for i in range(1,4)),
         *(f"{s}_leg_{i}" for s in "LR" for i in range(1,7)))
UPPER_STANCE = (0.,0.,0.,.4*math.pi,0.,0.,-.4*math.pi,0.)
def action_result(label,future):
    """Decode ROS GoalStatus and the typed bitbots result, independently of contact."""
    try:
        reply=future.result()
        status=reply.status
        result=reply.result.result if label=="kick" else reply.result.successful
    except Exception as exc:
        # The result channel failed. The physical outcome is still unknown.
        return dict(outcome="unknown",error=type(exc).__name__)
    # action_msgs/GoalStatus: a canceled Kick also carries Kick.Result.ABORTED.
    if status==5:
        outcome="canceled"
    elif status==6:
        outcome="failed"
    elif status==4:
        success=result==0 if label=="kick" else result is True
        outcome="completed" if success else "failed"
    else:
        outcome="unknown"
    return dict(status=status,result=result,outcome=outcome)


def attitude(quat):
    """Convert Webots NUE quaternion into roll/pitch/yaw relative to level ENU."""
    x,y,z,w=quat
    a=math.sqrt(.5)
    x,y,z,w=a*(w+x),a*(y-z),a*(z+y),a*(w-x)
    return [math.atan2(2*(w*x+y*z),1-2*(x*x+y*y)),
            math.asin(max(-1.,min(1.,2*(w*y-z*x)))),
            math.atan2(2*(w*z+x*y),1-2*(y*y+z*z))]


class Agent:
    def zero(self):
        self.generation+=1
        self.busy=False
        self.active=False
        self.node._arena_joint_override=False
        self.vel.publish(self.Twist())
        if self.handle is not None:
            self.handle.cancel_goal_async()
            self.handle=None
        # The walking controller owns the legs. Restore head AND arm targets
        # so a previous low-level command cannot persist across a restart.
        self.motors(NAMES[:8],UPPER_STANCE)

    def motors(self,names,values):
        for name,q in zip(names,values):
            motor=self.node.motors[name]
            lo,hi=motor.getMinPosition(),motor.getMaxPosition()
            motor.setVelocity(motor.getMaxVelocity())
            motor.setPosition(max(lo,min(hi,q)) if lo<hi else q)

    def send_action(self,client,goal):
        label="kick" if client is self.kicker else "stand"
        self.action_id+=1
        action_id=self.action_id
        epoch=self.epoch

        def record(event,**fields):
            if self.diagnostic:
                self.player.event(event,action=label,action_id=action_id,goal_epoch=epoch,
                                  elapsed=self.frame["elapsed"],**fields)

        if self.busy or not client.server_is_ready():
            record("skipped",reason="busy" if self.busy else "unavailable")
            return
        self.busy=True
        generation=self.generation

        def release():
            if generation==self.generation:
                self.busy=False
                self.handle=None

        def finished(future):
            try:
                if self.diagnostic:
                    record("result",**action_result(label,future))
            finally:
                release()

        def accepted(future):
            h=future.result()
            record("response",accepted=h.accepted)
            if not h.accepted:
                release()
            elif generation!=self.generation:
                h.cancel_goal_async()
                if self.diagnostic:
                    h.get_result_async().add_done_callback(finished)
            else:
                self.handle=h
                h.get_result_async().add_done_callback(finished)

        client.send_goal_async(goal).add_done_callback(accepted)

    def apply(self,command):
        twist=self.Twist()
        if "joints" in command:
            if self.busy:
                self.zero()
            self.vel.publish(twist)
            self.node._arena_joint_override=True
            self.motors(NAMES,command["joints"])
        else:
            if getattr(self.node,"_arena_joint_override",False):
                self.motors(NAMES[:8],UPPER_STANCE)
            self.node._arena_joint_override=False
            if "walk" in command:
                twist.linear.x,twist.linear.y,twist.angular.z=command["walk"]
            self.vel.publish(twist)
            if "head" in command and not self.busy:
                self.motors(NAMES[:2],command["head"])
            if "kick" in command:
                x,y,angle=command["kick"]
                kick=self.Kick.Goal()
                kick.header.frame_id="base_footprint"
                kick.ball_position.x=x
                kick.ball_position.y=y
                kick.kick_direction.z=math.sin(.5*angle)
                kick.kick_direction.w=math.cos(.5*angle)
                kick.kick_speed=1.
                self.send_action(self.kicker,kick)
            elif "stand" in command:
                up=self.DynUp.Goal()
                up.direction=command["stand"]
                self.send_action(self.recover,up)
        self.active=True
        self.last=self.node.robot.getTime()


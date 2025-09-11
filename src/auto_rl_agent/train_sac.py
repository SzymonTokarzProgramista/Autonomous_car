#!/usr/bin/env python3
import rclpy, numpy as np, torch, torch.nn as nn, torch.optim as optim, random, collections
from env_bridge import EnvBridge

class MLP(nn.Module):
    def __init__(self, inp, out):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(inp,128), nn.ReLU(),
            nn.Linear(128,128), nn.ReLU(),
            nn.Linear(128,out)
        )
    def forward(self,x): return self.net(x)

class SACPolicy:
    def __init__(self, obs_dim, act_dim=2, actor_lr=3e-4, critic_lr=3e-4, device='cpu'):
        self.actor = MLP(obs_dim, 2*act_dim).to(device)  # mean, log_std
        self.q1 = MLP(obs_dim+act_dim, 1).to(device)
        self.q2 = MLP(obs_dim+act_dim, 1).to(device)
        self.log_alpha = torch.tensor(0.0, requires_grad=True, device=device)
        self.target_entropy = -act_dim
        self.opt_actor = optim.Adam(self.actor.parameters(), lr=actor_lr)
        self.opt_q1 = optim.Adam(self.q1.parameters(), lr=critic_lr)
        self.opt_q2 = optim.Adam(self.q2.parameters(), lr=critic_lr)
        self.opt_alpha = optim.Adam([self.log_alpha], lr=actor_lr)
        self.device = device

    def sample_action(self, obs_np, eval_mode=False):
        obs = torch.tensor(obs_np, dtype=torch.float32, device=self.device).unsqueeze(0)
        out = self.actor(obs)
        mean, log_std = out[:, :2], out[:, 2:].clamp(-5, 2)
        std = log_std.exp()
        if eval_mode:
            act = mean
        else:
            noise = torch.randn_like(mean)
            act = mean + std * noise
        return act.squeeze(0).tanh().detach().cpu().numpy()  # in [-1,1]

# Replay
Transition = collections.namedtuple('T', 'o a r o2 d')
class Replay:
    def __init__(self, cap=500000): self.buf=collections.deque(maxlen=cap)
    def add(self,*x): self.buf.append(Transition(*x))
    def sample(self, bs):
        batch = random.sample(self.buf, bs)
        o = torch.tensor(np.stack([b.o for b in batch]), dtype=torch.float32)
        a = torch.tensor(np.stack([b.a for b in batch]), dtype=torch.float32)
        r = torch.tensor([b.r for b in batch], dtype=torch.float32).unsqueeze(1)
        o2= torch.tensor(np.stack([b.o2 for b in batch]), dtype=torch.float32)
        d = torch.tensor([b.d for b in batch], dtype=torch.float32).unsqueeze(1)
        return o,a,r,o2,d

def train():
    rclpy.init()
    env = EnvBridge()
    obs = env.reset()
    obs_dim = obs.shape[0]
    pol = SACPolicy(obs_dim)
    rep = Replay()
    gamma=0.99; tau=0.005; batch=256

    # target Q (soft update)
    q1_t = MLP(obs_dim+2, 1); q1_t.load_state_dict(pol.q1.state_dict())
    q2_t = MLP(obs_dim+2, 1); q2_t.load_state_dict(pol.q2.state_dict())

    total_steps = 300_000
    for step in range(total_steps):
        a = pol.sample_action(obs, eval_mode=False)
        obs2, rew, done, _ = env.step(a)
        rep.add(obs, a, rew, obs2, done)
        obs = obs2 if not done else env.reset()

        if len(rep.buf) < batch: 
            rclpy.spin_once(env, timeout_sec=0.0)
            continue

        o,a,r,o2,d = rep.sample(batch)
        with torch.no_grad():
            # next action
            out = pol.actor(o2); m, ls = out[:,:2], out[:,2:].clamp(-5,2)
            std = ls.exp(); eps = torch.randn_like(m); a2 = (m + std*eps).tanh()
            logp = (-0.5*((eps)**2 + 2*ls + np.log(2*np.pi))).sum(dim=1, keepdim=True)  # ~approx
            q1n = q1_t(torch.cat([o2,a2],dim=1))
            q2n = q2_t(torch.cat([o2,a2],dim=1))
            qn = torch.min(q1n,q2n) - pol.log_alpha.exp()*(-logp)  # entropy
            y = r + gamma*(1.0-d)*qn

        q1 = pol.q1(torch.cat([o,a],dim=1))
        q2 = pol.q2(torch.cat([o,a],dim=1))
        loss_q1 = ((q1 - y)**2).mean()
        loss_q2 = ((q2 - y)**2).mean()
        pol.opt_q1.zero_grad(); loss_q1.backward(); pol.opt_q1.step()
        pol.opt_q2.zero_grad(); loss_q2.backward(); pol.opt_q2.step()

        # actor
        out = pol.actor(o); m, ls = out[:,:2], out[:,2:].clamp(-5,2)
        std = ls.exp(); eps = torch.randn_like(m); a_pi = (m + std*eps).tanh()
        logp = (-0.5*((eps)**2 + 2*ls + np.log(2*np.pi))).sum(dim=1, keepdim=True)
        q1_pi = pol.q1(torch.cat([o,a_pi],dim=1))
        q2_pi = pol.q2(torch.cat([o,a_pi],dim=1))
        q_pi = torch.min(q1_pi,q2_pi)
        alpha = pol.log_alpha.exp()
        loss_actor = (alpha*(-logp) - q_pi).mean()
        pol.opt_actor.zero_grad(); loss_actor.backward(); pol.opt_actor.step()

        # alpha
        loss_alpha = -(pol.log_alpha * (-logp - pol.target_entropy).detach()).mean()
        pol.opt_alpha.zero_grad(); loss_alpha.backward(); pol.opt_alpha.step()

        # soft update
        with torch.no_grad():
            for tp, p in zip(q1_t.parameters(), pol.q1.parameters()):
                tp.data.mul_(1-tau).add_(tau*p.data)
            for tp, p in zip(q2_t.parameters(), pol.q2.parameters()):
                tp.data.mul_(1-tau).add_(tau*p.data)

        if step % 5000 == 0:
            print(f"step {step}")

    rclpy.shutdown()

if __name__ == '__main__':
    train()

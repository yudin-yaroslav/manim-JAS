from manim import *

class BilliardQuad2D(Scene):
	def reflect(self, val):
		val = (val + self.BOUNDS) % (4 * self.BOUNDS)
		return self.BOUNDS - abs(val - 2 * self.BOUNDS)

	def create_particle(self, vel, dissipating_time=0.5):
		dot = Dot(color="#FFD000", radius=self.RADIUS)
		
		x0 = np.random.uniform(-self.BOUNDS + 0.1, self.BOUNDS - 0.1)
		y0 = np.random.uniform(-self.BOUNDS + 0.1, self.BOUNDS - 0.1)

		dot.move_to(np.array([x0, y0, 0]))

		def dot_updater(dot_mob):
			time_val = self.t.get_value()
			x = self.reflect(vel[0] * time_val + x0);
			y = self.reflect(vel[1] * time_val + y0);
			dot_mob.move_to(np.array([x, y, 0]))
		dot.add_updater(dot_updater)

		trail = VGroup()
		last_pos = dot.get_center().copy()

		def trail_updater(trail_mob):
			nonlocal last_pos
			curr_pos = dot.get_center().copy()
			time_val = self.t.get_value()

			if np.linalg.norm(curr_pos - last_pos) > 1e-6:
				new_line = Line(
					last_pos,
					curr_pos,
					stroke_color="#FFD000",
					stroke_width = 2,
				)
				new_line.creation_time = time_val
				trail_mob.add(new_line)
				last_pos = curr_pos.copy()

			to_remove = []
			for line in trail_mob:
				age = time_val - getattr(line, "creation_time", 0)
				opacity = max(0.0, 1 - age / dissipating_time)

				opacity_factor = 1 - self.phase.get_value()
				line.set_stroke(opacity=opacity*opacity_factor)
				if opacity < 0.01:
					to_remove.append(line)

			for line in to_remove:
				trail_mob.remove(line)
		trail.add_updater(trail_updater)

		return dot, trail

	def construct(self):
		# constants
		self.LENGTH = 1.2
		self.RADIUS = 0.02
		self.BOUNDS = self.LENGTH - self.RADIUS
		self.DURATION = 15

		self.t = ValueTracker(0)
		self.phase = ValueTracker(0)
		self.add(self.phase)
		def phase_updater(phase_mob):
			time_val = self.t.get_value()
			alpha = np.clip((time_val - 5) / (6 - 5), 0, 1)
			phase_mob.set_value(alpha)
		self.phase.add_updater(phase_updater)

		# square
		square = Square(side_length=self.LENGTH * 2)
		square.set_stroke(color="#6D95F1", width=3)
		self.add(square)

		# dots & trace
		velocity_list = np.array([
			[1.0, 0.6],
			[0.8, -1.1],
			[-1.1, 0.2],
			[0.4, 1.4]
		])

		dots = []
		trails = []
		for velocity in velocity_list:
			dot, trail = self.create_particle(velocity)
			dots.append(dot)
			trails.append(trail)
			self.add(dot, trail)

		# quad
		quad = always_redraw(lambda: Polygon(
			dots[0].get_center(),
			dots[1].get_center(),
			dots[2].get_center(),
			dots[3].get_center(),
			color="#FFD000",
			stroke_width=1.0,
			stroke_opacity=self.phase.get_value(),
		))
		self.add(quad)
		
		# moving group
		moving_group = VGroup(square, *dots, *trails, quad)
		self.add(moving_group)

		# animation
		self.play(
			self.t.animate.set_value(self.DURATION),
			run_time=self.DURATION,
			rate_func=linear
		)


		self.wait()

(function (global) {
  class WeddingMusic {
    constructor() {
      this.audio = new Audio("assets/om-chant.m4a");
      this.audio.loop = true;
      this.audio.preload = "auto";
      this.audio.volume = 0;
      this.playing = false;
      this.fadeTimer = null;
      this.targetVolume = 0.32;
    }

    async start() {
      if (this.playing) return;
      this.playing = true;
      try {
        await this.audio.play();
        this.fadeTo(this.targetVolume, 1400);
      } catch (err) {
        this.playing = false;
        throw err;
      }
    }

    stop() {
      if (!this.playing) return;
      this.playing = false;
      this.fadeTo(0, 500, () => this.audio.pause());
    }

    toggle() {
      if (this.playing) {
        this.stop();
        return false;
      }
      this.start();
      return true;
    }

    fadeTo(target, ms, done) {
      clearInterval(this.fadeTimer);
      const start = this.audio.volume;
      const steps = Math.max(1, Math.round(ms / 40));
      let i = 0;
      this.fadeTimer = setInterval(() => {
        i += 1;
        const t = i / steps;
        this.audio.volume = start + (target - start) * t;
        if (i >= steps) {
          clearInterval(this.fadeTimer);
          this.audio.volume = target;
          if (done) done();
        }
      }, 40);
    }
  }

  global.WeddingMusic = WeddingMusic;
})(window);

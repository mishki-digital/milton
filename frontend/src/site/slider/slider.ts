import { INode, resolve } from 'aurelia';

import type { Slider, SliderOptions } from './swiper';

/**
 * <milton-slider>
 *   <div class="swiper"><div class="swiper-wrapper">…slides…</div></div>
 *   <button class="milton-slider__button milton-slider__button--prev">…</button>
 *   <button class="milton-slider__button milton-slider__button--next">…</button>
 *   <div class="milton-slider__pagination"></div>
 *   <script type="application/json">{…options…}</script>
 * </milton-slider>
 *
 * The element has no template and no shadow root: the markup above is
 * rendered by Django and stays ordinary page content. This class only starts
 * the slider when the element enters the page and stops it when it leaves.
 */
export class MiltonSlider {
  static template = '';

  private readonly host = resolve(INode) as HTMLElement;
  private slider?: Slider;
  private connected = false;

  attached(): void {
    this.connected = true;
    void this.start();
  }

  detaching(): void {
    this.connected = false;
    this.slider?.destroy();
    this.slider = undefined;
  }

  private async start(): Promise<void> {
    const { createSlider } = await import('./swiper');
    // The element may have left the page, or come back, while loading.
    if (this.connected && !this.slider) {
      this.slider = createSlider(this.host, this.readOptions());
    }
  }

  private readOptions(): SliderOptions {
    const script = this.host.querySelector(':scope > script[type="application/json"]');
    try {
      return JSON.parse(script?.textContent || '{}') as SliderOptions;
    } catch {
      return {};
    }
  }
}

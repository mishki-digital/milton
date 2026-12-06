// Everything that needs Swiper lives here, so it is loaded only on pages that
// have a slider (see slider.ts).
import Swiper from 'swiper';
import { A11y, Autoplay, EffectFade, Keyboard, Navigation, Pagination } from 'swiper/modules';
import type { A11yOptions, SwiperOptions } from 'swiper/types';

/**
 * What a responsive rule can change, as the Slider plugin writes it: Swiper's
 * own parameter names, and plain booleans for the buttons and the pagination.
 */
export interface SliderStep
  extends Pick<
    SwiperOptions,
    | 'slidesPerView'
    | 'slidesPerGroup'
    | 'spaceBetween'
    | 'slidesOffsetBefore'
    | 'slidesOffsetAfter'
    | 'centeredSlides'
    | 'speed'
    | 'loop'
    | 'allowTouchMove'
  > {
  /** Present where some screen shows the buttons; whether these screens do. */
  navigation?: boolean;
  /** The same for the pagination. */
  pagination?: boolean;
}

/**
 * What the Slider plugin writes into its JSON script: the values for the
 * narrowest screens, and under `breakpoints` what applies from a width on.
 */
export interface SliderOptions extends SliderStep, Pick<SwiperOptions, 'initialSlide' | 'effect'> {
  paginationType?: 'bullets' | 'fraction';
  autoplay?: { delay: number };
  keyboard?: boolean;
  /** A CSS aspect ratio such as "16 / 9" that every slide is fitted into. */
  aspectRatio?: string;
  /** Translated messages for screen readers. */
  a11y?: A11yOptions;
  breakpoints?: Record<string, SliderStep>;
}

export interface Slider {
  destroy(): void;
}

/** Swiper switches its buttons and its pagination on and off with `enabled`. */
function toSwiperStep(step: SliderStep): SwiperOptions {
  const { navigation, pagination, ...rest } = step;
  return {
    ...rest,
    ...(navigation === undefined ? {} : { navigation: { enabled: navigation } }),
    ...(pagination === undefined ? {} : { pagination: { enabled: pagination } }),
  };
}

export function createSlider(host: HTMLElement, options: SliderOptions): Slider | undefined {
  const viewport = host.querySelector<HTMLElement>(':scope > .swiper');
  if (!viewport) {
    return undefined;
  }

  const {
    navigation,
    pagination,
    paginationType,
    autoplay,
    keyboard,
    aspectRatio,
    a11y,
    breakpoints,
    ...layout
  } = options;
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  const bulletLabel = (number: number): string =>
    escapeAttribute((a11y?.paginationBulletMessage ?? '{{index}}').replace('{{index}}', String(number)));

  if (aspectRatio) {
    host.style.setProperty('--milton-slider-aspect-ratio', aspectRatio);
  }

  const swiper = new Swiper(viewport, {
    ...layout,
    ...(breakpoints
      ? {
          breakpoints: Object.fromEntries(
            Object.entries(breakpoints).map(([width, step]) => [width, toSwiperStep(step)]),
          ),
        }
      : {}),
    modules: [A11y, Autoplay, EffectFade, Keyboard, Navigation, Pagination],
    fadeEffect: { crossFade: true },
    a11y: { enabled: true, ...a11y },
    keyboard: { enabled: keyboard === true, onlyInViewport: true },
    autoplay:
      autoplay && !reducedMotion
        ? { delay: autoplay.delay, pauseOnMouseEnter: true, disableOnInteraction: false }
        : false,
    navigation:
      navigation === undefined
        ? false
        : {
            enabled: navigation,
            prevEl: host.querySelector<HTMLElement>(':scope > .milton-slider__button--prev'),
            nextEl: host.querySelector<HTMLElement>(':scope > .milton-slider__button--next'),
            disabledClass: 'milton-slider__button--disabled',
            lockClass: 'milton-slider__button--locked',
          },
    pagination:
      pagination === undefined
        ? false
        : {
            enabled: pagination,
            el: host.querySelector<HTMLElement>(':scope > .milton-slider__pagination'),
            type: paginationType ?? 'bullets',
            clickable: true,
            bulletClass: 'milton-slider__bullet',
            bulletActiveClass: 'milton-slider__bullet--active',
            // Real buttons with a number, so the pagination works unstyled.
            renderBullet: (index, className) =>
              `<button type="button" class="${className}" aria-label="${bulletLabel(index + 1)}">${index + 1}</button>`,
          },
  });

  swiper.on('slideChange', () => {
    host.dispatchEvent(
      new CustomEvent('milton:slide-change', {
        bubbles: true,
        detail: { index: swiper.realIndex },
      }),
    );
  });

  return { destroy: () => void swiper.destroy(true, true) };
}

function escapeAttribute(text: string): string {
  return text.replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;');
}

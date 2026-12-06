import { MiltonCollapsible } from './collapsible/collapsible';
import { MiltonSlider } from './slider/slider';

/**
 * Milton's custom elements, by tag name.
 *
 * A project that runs its own Aurelia build can import this map and define
 * the elements itself instead of loading the prebuilt milton.js.
 */
export const elements = {
  'milton-collapsible': MiltonCollapsible,
  'milton-slider': MiltonSlider,
};

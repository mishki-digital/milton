// Entry of the public-site bundle: milton.js and milton.css.
//
// Swiper's structural CSS comes first so milton's own rules can build on it.
// It is part of milton.css rather than loaded with the slider script, so a
// slider is laid out before any script has run.
import 'swiper/css';
import 'swiper/css/effect-fade';
import '../styles/index.scss';

import { defineElements } from '../shared/define';
import { elements } from './elements';

defineElements(elements);

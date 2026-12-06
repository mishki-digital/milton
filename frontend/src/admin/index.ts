// Entry of the admin bundle: milton-admin.js and milton-admin.css.
//
// A form loads both by adding `milton.forms.ADMIN_MEDIA` to its media. The
// bundle is a module, so it runs once the form is in the page.
import './admin.scss';

import { defineElements } from '../shared/define';
import { watchConditions } from './conditions';
import { elements } from './elements';

defineElements(elements);
watchConditions();

import { IWcElementRegistry } from '@aurelia/web-components';
import { Aurelia, type Constructable } from 'aurelia';

let aurelia: Aurelia | undefined;

/**
 * Register Aurelia components as native custom elements.
 *
 * Milton's markup is rendered by Django, so there is no Aurelia app to start.
 * The browser upgrades each element wherever it appears, including markup that
 * django CMS inserts after an edit, so nothing has to be re-initialised on a
 * content refresh. Content inside an element stays ordinary light DOM and is
 * never compiled by Aurelia.
 */
export function defineElements(elements: Record<string, Constructable>): void {
  aurelia ??= new Aurelia();
  const registry = aurelia.container.get(IWcElementRegistry);
  for (const [name, element] of Object.entries(elements)) {
    // The script may be evaluated again when the CMS refreshes content.
    if (!customElements.get(name)) {
      registry.define(name, element);
    }
  }
}

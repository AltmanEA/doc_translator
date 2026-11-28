---
title: Object.entries()
slug: Web/JavaScript/Reference/Global_Objects/Object/entries
---

{{JSRef}}

`Object.entries()` returns an array of the specified object's own enumerable properties in `[key, value]` format, in the same order as used in a {{jsxref("Statements/for...in", "for...in")}} loop (the difference being that for...in iterates over properties from the prototype chain). The order of elements in the array returned by `Object.entries()` does not depend on how the object was declared. If a specific order is needed, the array should be sorted before calling the method, e.g., `Object.entries(obj).sort((a, b) => a[0] - b[0]);`.

{{InteractiveExample("JavaScript Demo: Object.entries()")}}

```js interactive-example
const object1 = {
  a: "somestring",
  b: 42,
};

for (const [key, value] of Object.entries(object1)) {
  console.log(`${key}: ${value}`);
}

// Expected output:
// "a: somestring"
// "b: 42"
```

## Syntax

```
Object.entries(obj)
```

### Parameters

- `obj`
  - : An object whose enumerable properties will be returned as a `[key, value]` array.

### Return value

An array of each own enumerable property's key–value pairs `[key, value]`.

## Description

`Object.entries()` returns an array whose elements are arrays corresponding to the `[key, value]` property pairs found directly on the given object. The property order is the same as when iterating through the object's properties manually via a loop.

## Examples

```js
var obj = { foo: "bar", baz: 42 };
console.log(Object.entries(obj)); // [ ['foo', 'bar'], ['baz', 42] ]

// array as object
var obj = { 0: "a", 1: "b", 2: "c" };
console.log(Object.entries(obj)); // [ ['0', 'a'], ['1', 'b'], ['2', 'c'] ]

// array as object with random sorting of keys
var an_obj = { 100: "a", 2: "b", 7: "c" };
console.log(Object.entries(an_obj)); // [ ['2', 'b'], ['7', 'c'], ['100', 'a'] ]

// getFoo is property which isn't enumerable
var my_obj = Object.create(
  {},
  {
    getFoo: {
      value: function () {
        return this.foo;
      },
    },
  },
);
my_obj.foo = "bar";
console.log(Object.entries(my_obj)); // [ ['foo', 'bar'] ]

// non-object argument will be coerced to an object
console.log(Object.entries("foo")); // [ ['0', 'f'], ['1', 'o'], ['2', 'o'] ]
```

```
// returns an empty array for any primitive type, since primitives have no own properties
console.log(Object.entries(100)); // [ ]

// iterate through key-value gracefully
const obj = { a: 5, b: 7, c: 9 };
for (const [key, value] of Object.entries(obj)) {
  console.log(`${key} ${value}`); // "a 5", "b 7", "c 9"
}

// Or, using array extras
Object.entries(obj).forEach(([key, value]) => {
  console.log(`${key} ${value}`); // "a 5", "b 7", "c 9"
});
```

### Converting `Object` to `Map`

The {{jsxref("Map", "new Map()")}} constructor accepts iterables. With `Object.entries`, you can easily convert an {{jsxref("Object")}} to a {{jsxref("Map")}}:

```js
var obj = { foo: "bar", baz: 42 };
var map = new Map(Object.entries(obj));
console.log(map); // Map { foo: "bar", baz: 42 }
```

### Iterating over an `Object`

Using the [Destructuring Assignment](/ru/docs/Web/JavaScript/Reference/Operators/Destructuring#%D0%A0%D0%B0%D0%B7%D0%B1%D0%BE%D1%80_%D0%BC%D0%B0%D1%81%D1%81%D0%B8%D0%B2%D0%BE%D0%B2) feature, you can easily iterate over objects.

```
const obj = { foo: 'bar', baz: 42 };
Object.entries(obj).forEach(([key, value]) => console.log(`${key}: ${value}`)); // "foo: bar", "baz: 42"
```

## Polyfill

To add `Object.entries` support in older environments that don't natively support it, you can find a polyfill in the [tc39/proposal-object-values-entries](https://github.com/tc39/proposal-object-values-entries) or [es-shims/Object.entries](https://github.com/es-shims/Object.entries) repositories.

## Specifications

{{Specifications}}

## Browser compatibility

{{Compat}}

## See also

- [Enumerability and ownership of properties](/ru/docs/Web/JavaScript/Guide/Enumerability_and_ownership_of_properties)
- {{jsxref("Object.keys()")}}
- {{jsxref("Object.values()")}} {{experimental_inline}}
- {{jsxref("Object.prototype.propertyIsEnumerable()")}}
- {{jsxref("Object.create()")}}
- {{jsxref("Object.getOwnPropertyNames()")}}
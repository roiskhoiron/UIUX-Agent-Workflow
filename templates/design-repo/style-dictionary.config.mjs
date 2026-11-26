// Token DTCG di tokens/ -> build/ per platform. Jalankan: npm run tokens
// Satuan sumber selalu px. Android: dp (ukuran huruf sp). iOS: CGFloat (pt).
import StyleDictionary from 'style-dictionary';

const px = (t) => parseFloat(t.$value ?? t.value);
const isDimension = (t) => (t.$type ?? t.type) === 'dimension';
const isFontSize = (t) => isDimension(t) && t.path[0] === 'font' && t.path[1] === 'size';
const isDuration = (t) => (t.$type ?? t.type) === 'duration';
const is = (...types) => (t) => types.includes(t.$type ?? t.type);

StyleDictionary.registerTransform({
  name: 'uiux/android-dimen', type: 'value', filter: isDimension,
  transform: (t) => `${px(t)}${isFontSize(t) ? 'sp' : 'dp'}`,
});
StyleDictionary.registerTransform({
  name: 'uiux/android-ms', type: 'value', filter: isDuration,
  transform: (t) => String(px(t)),
});
StyleDictionary.registerTransform({
  name: 'uiux/swift-cgfloat', type: 'value', filter: isDimension,
  transform: (t) => `CGFloat(${px(t)})`,
});
StyleDictionary.registerTransform({
  name: 'uiux/swift-seconds', type: 'value', filter: isDuration,
  transform: (t) => `TimeInterval(${px(t) / 1000})`,
});

export default {
  source: ['tokens/**/*.json'],
  platforms: {
    css: {
      transformGroup: 'css',
      buildPath: 'build/css/',
      files: [{ destination: 'tokens.css', format: 'css/variables', options: { outputReferences: true } }],
    },
    android: {
      transforms: ['attribute/cti', 'name/snake', 'color/hex8android', 'uiux/android-dimen', 'uiux/android-ms'],
      buildPath: 'build/android/',
      files: [
        { destination: 'colors.xml', format: 'android/resources', filter: is('color'), options: { outputReferences: false } },
        { destination: 'dimens.xml', format: 'android/resources', filter: is('dimension'), options: { resourceType: 'dimen' } },
        { destination: 'integers.xml', format: 'android/resources', filter: is('duration', 'fontWeight'), options: { resourceType: 'integer' } },
      ],
    },
    ios: {
      transforms: ['attribute/cti', 'name/camel', 'color/UIColorSwift', 'uiux/swift-cgfloat', 'uiux/swift-seconds'],
      buildPath: 'build/ios/',
      files: [{
        destination: 'Tokens.swift', format: 'ios-swift/class.swift',
        filter: is('color', 'dimension', 'duration', 'fontWeight', 'number'),
        options: { className: 'Tokens', import: ['UIKit'], outputReferences: false },
      }],
    },
  },
};

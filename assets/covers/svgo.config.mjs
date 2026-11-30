// SVGO settings for the covers imported from Figma (used by import-figma.py).
// Safe for the animated covers: keeps IDs (they are the Figma layer names the script
// looks for), groups (animation wrappers), classes, hidden elements (the point of light
// rests at opacity 0), element order and transforms. It only shortens numbers, path data
// and colours, and drops editor clutter.
export default {
  multipass: true,
  floatPrecision: 2,
  js2svg: { pretty: true, indent: 1 },
  plugins: [
    {
      name: 'preset-default',
      params: {
        overrides: {
          cleanupIds: false,
          inlineStyles: false,
          minifyStyles: false,
          removeViewBox: false,
          removeHiddenElems: false,
          removeUnknownsAndDefaults: false,
          removeUselessStrokeAndFill: false,
          convertShapeToPath: false,
          moveElemsAttrsToGroup: false,
          moveGroupAttrsToElems: false,
          collapseGroups: false,
          mergePaths: false,
          removeEmptyContainers: false,
          sortAttrs: false,
          convertTransform: false,
          removeTitle: false,
          removeDesc: false,
          convertPathData: { applyTransforms: false, floatPrecision: 2 },
        },
      },
    },
  ],
};

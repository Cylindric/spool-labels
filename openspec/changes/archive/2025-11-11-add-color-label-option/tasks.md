# Implementation Tasks

## 1. Core Label Generation
- [x] 1.1 Create `LabelGenerator` class to handle text label creation
- [x] 1.2 Implement text rendering with Pillow (PIL.ImageDraw and PIL.ImageFont)
- [x] 1.3 Add method to combine QR code image with text label
- [x] 1.4 Calculate appropriate font size and positioning
- [x] 1.5 Handle missing or empty `color` field gracefully

## 2. Image Composition
- [x] 2.1 Implement horizontal image composition (QR code + text)
- [x] 2.2 Add padding/spacing between QR code and text
- [x] 2.3 Ensure text is vertically centered relative to QR code
- [x] 2.4 Set appropriate background color (white) for composite image

## 3. CLI Integration
- [x] 3.1 Add `--add-label` / `--no-label` CLI option to enable/disable labels
- [x] 3.2 Pass label option through to generator
- [x] 3.3 Update help text to document the new option
- [x] 3.4 Ensure backward compatibility (labels off by default)

## 4. Generator Integration
- [x] 4.1 Update `SpoolLabelGenerator` to accept label enable parameter
- [x] 4.2 Conditionally apply label based on option
- [x] 4.3 Extract color from spool data
- [x] 4.4 Log when labels are skipped due to missing color data

## 5. Testing
- [x] 5.1 Write unit tests for LabelGenerator class
- [x] 5.2 Write unit tests for image composition
- [x] 5.3 Write integration tests with --add-label option
- [x] 5.4 Test with missing color field
- [x] 5.5 Test with empty color field
- [x] 5.6 Verify QR codes remain scannable with labels added

## 6. Documentation
- [x] 6.1 Update README.md with --add-label option examples
- [x] 6.2 Add inline code documentation
- [x] 6.3 Document label format and positioning

## 7. Quality Assurance
- [x] 7.1 Test with actual data file (data/my-spools.json)
- [x] 7.2 Verify label positioning and readability
- [x] 7.3 Ensure QR codes still scan correctly
- [x] 7.4 Run full test suite

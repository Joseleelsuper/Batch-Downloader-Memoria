$pdf_mode = 1;
$out_dir = 'build';
$aux_dir = "$out_dir/auxiliares";
$emulate_aux = 1;

# SyncTeX necesita su PDF al lado. El editor usa esa copia de trabajo
# y latexmk publica solo el PDF en build/.
$out2_dir = $out_dir;
@out2_exts = ('pdf');
$out_dir = $aux_dir if grep { /^--?synctex=-?[1-9]/ } @ARGV;

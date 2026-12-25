$pdf_mode = 1;
$out_dir = 'build';
$aux_dir = "$out_dir/auxiliares";
$emulate_aux = 1;

@default_files = ('memoria.tex', 'anexos.tex', 'manual_usuario.tex', 'manual_programador.tex');

# Con SyncTeX, el editor abre el PDF de trabajo junto a los auxiliares.
# Solo se publican los cuatro documentos del TFG en la raíz de build/.
if (defined &add_hook) {
    $out2_dir = $out_dir;
    $out_dir = $aux_dir;
    add_hook('compile_begin', sub {
        my %doc = @_;
        @out2_exts = $doc{root_name} =~ /^(memoria|anexos|manual_usuario|manual_programador)$/ ? ('pdf') : ();
        return 0;
    });
}

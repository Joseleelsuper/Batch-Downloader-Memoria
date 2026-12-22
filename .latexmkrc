$pdf_mode = 1;
$out_dir = 'build';
$aux_dir = "$out_dir/auxiliares";
$emulate_aux = 1;

# Con SyncTeX, el editor abre el PDF de trabajo junto a los auxiliares.
# Solo se publican los dos documentos del TFG en la raíz de build/.
if (defined &add_hook) {
    $out2_dir = $out_dir;
    $out_dir = $aux_dir;
    add_hook('compile_begin', sub {
        my %doc = @_;
        @out2_exts = $doc{root_name} =~ /^(memoria|anexos)$/ ? ('pdf') : ();
        return 0;
    });
}

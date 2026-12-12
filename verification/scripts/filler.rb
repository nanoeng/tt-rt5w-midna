# Ruby equivalent of IHP filler.py (runs the unmodified official .lym macros)
base = File.join(ENV['PDK_ROOT'], ENV['PDK'], 'libs.tech/klayout/tech/macros')
['ActGatP','Metal','TopMetal'].each do |a|
  puts "Start filling #{a}"
  RBA::Macro.new(File.join(base, "sg13g2_filler_#{a}.lym")).run
end
RBA::CellView.active.layout.write($output_file)

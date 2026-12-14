base = File.join(ENV['PDK_ROOT'], ENV['PDK'], 'libs.tech/klayout/tech/macros')
['ActGatP','Metal'].each do |a|
  puts "Start filling #{a}"
  RBA::Macro.new(File.join(base, "sg13cmos5l_filler_#{a}.lym")).run
end
RBA::CellView.active.layout.write($output_file)

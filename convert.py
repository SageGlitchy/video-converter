import subprocess
import sys
import os
import imageio_ffmpeg

def convert_mpg_to_mp4(input_path, output_path):
    """Converts a video from MPG format to MP4 using imageio-ffmpeg."""
    # Retrieve the path to the ffmpeg executable packaged with imageio-ffmpeg
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    
    # Define standard H.264 transcoding arguments
    cmd = [
        ffmpeg_exe,
        '-y',                 # Overwrite output files if they exist
        '-i', input_path,     # Input MPG file
        '-c:v', 'libx264',    # Video codec: H.264
        '-preset', 'ultrafast',# Maximum encoding speed
        '-crf', '23',         # Constant Rate Factor (standard H.264 visual quality)
        '-c:a', 'aac',        # Audio codec: AAC
        '-b:a', '128k',       # Audio bitrate
        output_path           # Destination MP4 file path
    ]
    
    print(f"Starting conversion:\nSource:      {input_path}\nDestination: {output_path}\n")
    
    try:
        # Spawn the ffmpeg subprocess
        process = subprocess.Popen(
            cmd, 
            stdout=subprocess.PIPE, 
            stderr=subprocess.STDOUT, 
            text=True, 
            encoding='utf-8'
        )
        
        # Read the output stream line-by-line to extract real-time progress updates
        while True:
            line = process.stdout.readline()
            if not line and process.poll() is not None:
                break
            if line:
                line_str = line.strip()
                # Intercept ffmpeg's standard progress outputs
                if any(kw in line_str for kw in ["frame=", "size=", "time=", "bitrate="]):
                    sys.stdout.write(f"\rProgress: {line_str}")
                    sys.stdout.flush()
        
        process.wait()
        print("\n\nConversion process finished!")
        
        if process.returncode == 0:
            print(f"Success! Converted file is saved at: {output_path}")
        else:
            print(f"Error: ffmpeg exited with non-zero status code: {process.returncode}")
            
    except FileNotFoundError:
        print("Error: Could not locate the ffmpeg executable from imageio-ffmpeg.")
    except Exception as e:
        print(f"An unexpected error occurred during transcoding: {e}")

if __name__ == "__main__":
    # 1. Check command line arguments first
    if len(sys.argv) > 2:
        input_file = sys.argv[1]
        output_file = sys.argv[2]
    else:
        # 2. Fall back to interactive command line inputs
        print("=== MPG to MP4 Video Converter ===")
        input_file = r" " #TODO: Add input file location
        if not os.path.exists(input_file):
            print(f"Error: The input file does not exist: {input_file}")
            sys.exit(1)
            
        output_file = r" " #TODO: Add output file location
        if not output_file:
            base_name, _ = os.path.splitext(input_file)
            output_file = base_name + ".mp4"

    # Normalize paths to run correctly on Windows
    input_file = os.path.abspath(input_file)
    if os.path.isdir(output_file):
        # If output path is a directory, save the file inside it using the input file's name with an .mp4 extension
        base_name, _ = os.path.splitext(os.path.basename(input_file))
        output_file = os.path.join(output_file, base_name + ".mp4")
    output_file = os.path.abspath(output_file)
    
    convert_mpg_to_mp4(input_file, output_file)

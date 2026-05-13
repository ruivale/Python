

Pre-req:
    $python.exe -m pip install tinytag


Description:
 - given a MP3 source dir, the program create, for each dir, a M3U file w/ all the MP3s found inside it. Child dirs, inside each dir found in the given MP3s dir, will be scan and its MP3s will be added to the main dir M3U file.

   - dealing w/ dir inside dirs. I.e., f.i., the following dir tree:
     Home  
         DirA
             DirA1
                 MP3 File
             MP3 File
         DirB
             MP3 File
     
     will create M3U files: Home/DirA.m3u, Home/DirA/DirA1.m3u and Home/DirB.m3u



How to use the create_playlist:

	XPTO> python.exe create_playlists.py mp3s_dir


